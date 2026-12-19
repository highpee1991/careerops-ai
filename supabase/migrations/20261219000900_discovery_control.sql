-- Owner-scoped research inventory. Only reviewed configuration supplies network targets.
alter table public.source_runs add column finished_at timestamptz, add column metrics jsonb;
create index version_evidence on public.job_versions(owner_id,source,external_id);
create table public.employers (
 owner_id uuid references public.app_owner(owner_id) default auth.uid(),
 name text not null check(length(name) between 1 and 160),
 identity_key text generated always as (regexp_replace(lower(name),'[^a-z0-9]','','g')) stored,
 provider text, slug text, evidence text, website text, careers text,
 geography text, hiring_evidence text, industry text, teams text, notes text,
 verified_at timestamptz, enabled boolean not null default false,
 priority int not null default 50 check(priority between 0 and 100),
 hours int not null default 6 check(hours between 6 and 720),
 primary key(owner_id,identity_key), unique(owner_id,provider,slug),
 check(identity_key<>'' and (not enabled or (verified_at is not null and evidence is not null and slug is not null)))
);
create table public.discovery_preferences(
 owner_id uuid primary key references public.app_owner(owner_id) default auth.uid(),
 queries text[] not null default '{}', exclusions text[] not null default '{}',
 paused text[] not null default '{}', budget int default 30 check(budget between 1 and 100)
);
do $$
declare t text;
begin
 foreach t in array array['employers','discovery_preferences'] loop
 execute format('alter table public.%I enable row level security',t);
 execute format('revoke all on public.%I from public,anon,authenticated',t);
 execute format('grant select,insert,update on public.%I to authenticated',t);
 execute format('create policy owner_only on public.%I to authenticated using
 (owner_id=auth.uid() and exists(select from public.app_owner)) with check
 (owner_id=auth.uid() and exists(select from public.app_owner))',t);
 end loop;
end $$;

create function public.seed_discovery() returns trigger language plpgsql set search_path='' as $$
begin
 insert into public.employers(owner_id,name,provider,slug,evidence,careers,website,enabled,verified_at)
 select new.owner_id,name,provider,slug,proof,proof,site,active,case when active then date '2026-12-19' end
 from (values
 ('Grafana Labs','greenhouse','grafanalabs','https://grafana.com/about/careers/open-positions/','https://grafana.com',true),
 ('Moniepoint','greenhouse','moniepoint','https://job-boards.greenhouse.io/moniepoint','https://moniepoint.com',true),
 ('Paystack','greenhouse','paystack','https://job-boards.greenhouse.io/paystack','https://paystack.com',false),
 ('Canonical','greenhouse','canonical','https://job-boards.greenhouse.io/canonical','https://canonical.com',true),
 ('Binance','lever','binance','https://jobs.lever.co/binance','https://binance.com',true),
 ('Sysdig','lever','sysdig','https://jobs.lever.co/sysdig','https://sysdig.com',true),
 ('M-KOPA','ashby','M-KOPA','https://jobs.ashbyhq.com/M-KOPA','https://m-kopa.com',true),
 ('Supabase','ashby','supabase','https://jobs.ashbyhq.com/supabase','https://supabase.com',true)
 ) b(name,provider,slug,proof,site,active) on conflict do nothing;
 insert into public.employers(owner_id,name)
 select new.owner_id,n from unnest(array[
 'Flutterwave',
 'Interswitch',
 'Kuda',
 'Andela',
 'OPay',
 'PalmPay',
 'FairMoney',
 'Paga',
 'SeamlessHR',
 'Microsoft',
 'GitLab',
 'Cloudflare',
 'DigitalOcean',
 'Elastic',
 'Automattic',
 'Docker',
 'Red Hat',
 'Datadog',
 'HashiCorp',
 'Vercel',
 'Sentry',
 'Mozilla',
 'Wikimedia Foundation',
 'Cowrywise',
 'PiggyVest',
 'Carbon',
 'LemFi',
 'Chipper Cash',
 'Branch International',
 'MTN Nigeria',
 'Airtel Africa',
 'MainOne',
 'IHS Towers',
 'Stanbic IBTC',
 'Access Bank',
 'GTCO',
 'UBA',
 'Zenith Bank',
 'FirstBank',
 'Reliance Health',
 'Helium Health',
 'Jumia',
 'Konga',
 'TradeDepot',
 'Moove',
 'MAX',
 'Nomba',
 'Bamboo',
 'Risevest',
 'Fincra',
 'Zone',
 'SystemSpecs',
 'Yoco',
 'Wave',
 'Safaricom',
 'Twiga Foods',
 'mPharma',
 'Cellulant',
 'Onafriq',
 'Carry1st',
 'Paymob',
 'MNT-Halan',
 'Wasoko',
 'Bolt',
 'Uber',
 'Amazon',
 'Google',
 'IBM',
 'Oracle',
 'SAP',
 'Cisco',
 'Broadcom',
 'Akamai',
 'Fastly',
 'Netlify',
 'Render',
 'Fly.io',
 'Railway',
 'Neon',
 'PlanetScale',
 'MongoDB',
 'Redis',
 'Confluent',
 'Cockroach Labs',
 'Civo',
 'OVHcloud',
 'Hetzner',
 'Scaleway',
 'Tailscale',
 'Teleport',
 'Pulumi',
 'Spacelift',
 'CircleCI',
 'Buildkite',
 'GitHub',
 'Atlassian',
 'Sourcegraph',
 'JetBrains',
 'Zapier',
 'Buffer',
 'Remote',
 'Deel',
 'Oyster',
 'Doist',
 'Linux Foundation',
 'Chainguard',
 'Snyk',
 'Sonar',
 'CloudBees',
 'Mirantis']) n on conflict do nothing;
 return new;
end $$;
revoke execute on function public.seed_discovery() from public,anon,authenticated;
create trigger seed_watchlist after insert on public.app_owner for each row execute function public.seed_discovery();
create trigger initial_watchlist after update on public.app_owner for each row execute function public.seed_discovery();
update public.app_owner set owner_id=owner_id;
drop trigger initial_watchlist on public.app_owner;

create or replace view public.discovery with (security_invoker=true) as
select v.*, (v.first_seen_at at time zone 'Africa/Lagos')::date=(now() at time zone 'Africa/Lagos')::date as today,
 o.sources, o.current_data,
 case when o.closed then 'Closed'
 when v.latest < now()-interval '168 hours' then 'Expired'
 when o.excluded is not null then o.excluded
 when o.conflict or v.earliest is null or v.earliest < now()-interval '168 hours' or v.latest>now() then 'Verify date'
 when o.review is not null then o.review else 'Eligible' end as decision
from public.vacancies v cross join lateral (
 select jsonb_agg(jsonb_build_object('source',source,'url',data->>'url','posted',data->>'posted','updated',data->>'updated','location',data->>'location','restrictions',data->>'restrictions') order by source) as sources,
 (jsonb_agg(data order by last_seen_at desc,source)->0) as current_data,
 (select max((h.data->>'early')::timestamptz)>min((h.data->>'late')::timestamptz)
  from public.job_versions h join public.job_origins r using(owner_id,source,external_id)
  where r.job_id=v.id) as conflict,
 bool_or((data->>'closed')::boolean or coalesce((data->>'expiry')::timestamptz<=now(),false)) as closed,
 min(data->>'rule') filter(where data->>'rule' not in ('Eligible','Verify location','Verify restrictions')) as excluded,
 min(data->>'rule') filter(where data->>'rule' like 'Verify%') as review
 from public.job_origins where job_id=v.id
) o where o.current_data is not null;

create view public.decision_counts with (security_invoker=true) as
select decision,count(*) as total from public.discovery group by decision;
revoke all on public.decision_counts from public,anon;
grant select on public.decision_counts to authenticated;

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

create function public.run_quality(run_id uuid) returns jsonb language sql security invoker set search_path='' as $$
 with observed as (
 select distinct d.id,d.decision,d.earliest,d.latest,d.first_seen_at>=r.started_at as novel,d.score
 from public.source_runs r join public.job_origins o on o.source=r.source and o.last_seen_at>=r.started_at
 join public.ranked_discovery d on d.id=o.job_id
 where r.id=run_id and r.outcome='running'
 )
 select jsonb_build_object('unique',count(*),'new',count(*) filter(where novel),
 'known',count(*) filter(where not novel),'unknown',count(*) filter(where earliest is null),
 'fresh',count(*) filter(where earliest>=now()-interval '168 hours' and latest<=now()),
 'scored',count(score),'strong',count(*) filter(where score>=70),
 'decisions',(select jsonb_object_agg(decision,n) from (select decision,count(*) n from observed group by decision) q))
 from observed
$$;
revoke execute on function public.run_quality from public,anon;
grant execute on function public.run_quality to authenticated;
