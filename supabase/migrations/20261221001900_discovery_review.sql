-- Snapshot checks are independent of publication, profile fit and application history.
create table public.vacancy_checks(
 owner_id uuid not null default auth.uid(),
 job_id uuid not null,
 checked_at timestamptz not null default now() check(checked_at<=now()),
 availability text not null check(availability in ('Form visible','Advertised','Unconfirmed')),
 evidence_url text not null check(evidence_url ~ '^https://[A-Za-z0-9.-]+/[^[:space:]]*$'),
 board text, requisition text,
 primary key(owner_id,job_id,checked_at),
 foreign key(owner_id,job_id) references public.vacancies(owner_id,id),
 check((board is null and requisition is null) or
       (board is not null and requisition is not null and board ~ '^greenhouse:[A-Za-z0-9_-]+$'
        and requisition ~ '^[0-9]+$' and evidence_url in (
         'https://job-boards.greenhouse.io/'||split_part(board,':',2)||'/jobs/'||requisition,
         'https://job-boards.eu.greenhouse.io/'||split_part(board,':',2)||'/jobs/'||requisition)))
);
alter table public.vacancy_checks enable row level security;
revoke all on public.vacancy_checks from public,anon,authenticated;
grant select,insert on public.vacancy_checks to authenticated;
create policy owner_checks on public.vacancy_checks for all to authenticated
 using (owner_id=auth.uid() and exists(select from public.app_owner))
 with check(owner_id=auth.uid() and exists(select from public.app_owner));

create view public.discovery_review with (security_invoker=true) as
select d.*, c.checked_at, c.evidence_url,
 case when d.decision='Closed' then 'Closed'
      when c.checked_at < now()-interval '7 days' then 'Recheck'
      else coalesce(c.availability,'Unconfirmed') end as availability,
 case when h.conflict then 'Conflicting dates'
      when d.earliest is null or d.latest is null then 'Date unknown'
      when d.latest < now()-(select public.publication_days())*interval '24 hours' then 'Outside window'
      when d.decision='Verify date' or d.latest>now()
        or d.earliest < now()-(select public.publication_days())*interval '24 hours' then 'Date uncertain'
      else 'Within window' end as freshness,
 h.employer_date
from public.discovery_filters d
left join lateral (
 select * from public.vacancy_checks vc where vc.job_id=d.id and vc.owner_id=d.owner_id
 order by checked_at desc limit 1
) c on true
left join lateral (
 select max((v.data->>'early')::timestamptz)>min((v.data->>'late')::timestamptz) as conflict,
 min((v.data->>'early')::timestamptz) filter(where o.source like 'greenhouse:%'
    and v.data->>'early'=v.data->>'late') as employer_date
 from public.job_origins o join public.job_versions v using(owner_id,source,external_id)
 where o.job_id=d.id and o.owner_id=d.owner_id
) h on true;
revoke all on public.discovery_review from public,anon;
grant select on public.discovery_review to authenticated;

create or replace function public.record_listings(provider text, items jsonb)
returns void language plpgsql security invoker set search_path='' as $$
declare j jsonb; target uuid; old_data jsonb; ext text;
begin
 if not exists(select from public.app_owner) then raise exception 'Owner required'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtext(auth.uid()::text));
 perform pg_advisory_xact_lock(hashtextextended(auth.uid()::text,42));
 for j in select * from jsonb_array_elements(items) loop
  ext:=j->>'external_id';
  select job_id,data into target,old_data from public.job_origins where source=provider and external_id=ext;
  -- An exact, manually checked employer ID can connect a syndicated URL.
  -- Never merge on a similar title alone or when two records claim the ID.
  if target is null and provider like 'greenhouse:%' then
   select (array_agg(distinct c.job_id))[1] into target
    from public.vacancy_checks c join public.vacancies v on (v.id,v.owner_id)=(c.job_id,c.owner_id)
    where c.board=provider and c.requisition=ext and v.identity_key=j->>'identity'
    having count(distinct c.job_id)=1;
  end if;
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
