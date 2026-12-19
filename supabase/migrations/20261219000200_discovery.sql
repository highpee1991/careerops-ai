create table public.source_runs(
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null references public.app_owner(owner_id) default auth.uid(),
 source text not null, started_at timestamptz not null default now(),
 outcome text not null check(outcome in ('running','success','partial','failed')),
 scanned integer default 0, retained integer default 0, pages integer default 0,
 invalid integer default 0, detail text, retry_at timestamptz
);
create index source_history on public.source_runs(owner_id,source,started_at desc);

create table public.vacancies(
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null references public.app_owner(owner_id) default auth.uid(),
 identity_key text not null, canonical_url text not null,
 first_seen_at timestamptz not null default now(), last_seen_at timestamptz not null default now(),
 earliest timestamptz, latest timestamptz, unique(owner_id,id)
);
create index vacancy_identity on public.vacancies(owner_id,identity_key);

create table public.job_origins(
 owner_id uuid not null default auth.uid(), source text not null, external_id text not null,
 job_id uuid not null, first_seen_at timestamptz not null default now(),
 last_seen_at timestamptz not null default now(), data jsonb not null,
 primary key(owner_id,source,external_id),
 foreign key(owner_id,job_id) references public.vacancies(owner_id,id)
);
create index origin_lookup on public.job_origins(owner_id,job_id);
create table public.job_versions(
 id uuid primary key default gen_random_uuid(), owner_id uuid not null default auth.uid(),
 source text not null, external_id text not null, observed_at timestamptz not null default now(),
 data jsonb not null, foreign key(owner_id,source,external_id)
 references public.job_origins(owner_id,source,external_id)
);
do $$
declare t text;
begin
 foreach t in array array['source_runs','vacancies','job_origins','job_versions'] loop
 execute format('alter table public.%I enable row level security',t);
 execute format('revoke all on public.%I from anon,authenticated',t);
 execute format('grant select,insert,update on public.%I to authenticated',t);
 execute format('create policy owner_only on public.%I to authenticated using
 (owner_id=auth.uid() and exists(select from public.app_owner)) with check
 (owner_id=auth.uid() and exists(select from public.app_owner))',t);
 end loop;
end $$;
revoke update on public.job_versions from authenticated;

create function public.record_listings(provider text, items jsonb)
returns void language plpgsql security invoker set search_path='' as $$
declare j jsonb; target uuid; old_data jsonb; ext text;
begin
 if not exists(select from public.app_owner) then raise exception 'Owner required'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtext(auth.uid()::text));
 for j in select * from jsonb_array_elements(items) loop
  ext:=j->>'external_id';
  select job_id,data into target,old_data from public.job_origins where source=provider and external_id=ext;
  if target is null then
   select id into target from public.vacancies where identity_key=j->>'identity'
    and (canonical_url=j->>'canonical' or exists(
      select from public.job_origins o where o.job_id=vacancies.id and o.source<>provider
      and length(j->>'description')>=100 and o.data->>'description'=j->>'description'))
    order by first_seen_at limit 1;
  end if;
  if target is null then
   insert into public.vacancies(identity_key,canonical_url) values(j->>'identity',j->>'canonical') returning id into target;
  end if;
  update public.vacancies set last_seen_at=now(),
   earliest=least(earliest,(j->>'early')::timestamptz),latest=least(latest,(j->>'late')::timestamptz)
   where id=target;
  insert into public.job_origins(source,external_id,job_id,data) values(provider,ext,target,j)
   on conflict(owner_id,source,external_id) do update set last_seen_at=now(),data=excluded.data;
  if old_data is distinct from j then
   insert into public.job_versions(source,external_id,data) values(provider,ext,j);
  end if;
 end loop;
end $$;
revoke execute on function public.record_listings(text,jsonb) from public,anon;
grant execute on function public.record_listings(text,jsonb) to authenticated;

create view public.discovery with (security_invoker=true) as
select v.*, (v.first_seen_at at time zone 'Africa/Lagos')::date=(now() at time zone 'Africa/Lagos')::date as today,
 o.sources, o.current_data,
 case when o.closed then 'Closed'
 when v.latest < now()-interval '168 hours' then 'Expired'
 when o.excluded is not null then o.excluded
 when v.earliest is null or v.earliest < now()-interval '168 hours' or v.latest>now() then 'Verify date'
 when o.review is not null then o.review else 'Eligible' end as decision
from public.vacancies v cross join lateral (
 select jsonb_agg(jsonb_build_object('source',source,'url',data->>'url','posted',data->>'posted','updated',data->>'updated','location',data->>'location','restrictions',data->>'restrictions') order by source) as sources,
 (jsonb_agg(data order by last_seen_at desc,source)->0) as current_data,
 bool_or((data->>'closed')::boolean or coalesce((data->>'expiry')::timestamptz<=now(),false)) as closed,
 min(data->>'rule') filter(where data->>'rule' not in ('Eligible','Verify location','Verify restrictions')) as excluded,
 min(data->>'rule') filter(where data->>'rule' like 'Verify%') as review
 from public.job_origins where job_id=v.id
) o where o.current_data is not null;
revoke all on public.discovery from public,anon;
grant select on public.discovery to authenticated;
create view public.source_health with (security_invoker=true) as
select distinct on(source) * from public.source_runs order by source,started_at desc;
revoke all on public.source_health from public,anon;
grant select on public.source_health to authenticated;
