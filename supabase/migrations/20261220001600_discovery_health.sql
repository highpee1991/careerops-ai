-- Separate current policy and effective retry time from the last recorded outcome.
create view public.discovery_health with (security_invoker=true) as
with targets as (
 select provider||':'||slug as source, enabled, hours from public.employers where provider is not null
 union all
 select name,true,0 from unnest(array['wwr','himalayas','jobicy','remoteok','remotive']) name
)
select coalesce(t.source,h.source) as source,h.started_at,h.outcome,h.detail,h.scanned,h.retained,h.invalid,
 greatest(h.retry_at,h.started_at + make_interval(hours=>t.hours)) as retry_at,
 case when exists(select from public.discovery_preferences p where split_part(coalesce(t.source,h.source),':',1)=any(p.paused)) then 'Paused'
 when t.enabled is false or (t.source is null and h.source like '%:%') then 'Disabled'
 when h.outcome is null then 'Awaiting first scan'
 when h.outcome='success' then 'Operational'
 when h.outcome='failed' then 'Failed'
 else initcap(h.outcome) end as state
from targets t full join public.source_health h using(source)
where exists(select from public.app_owner);

create view public.discovery_cohorts with (security_invoker=true) as
select count(*) filter(where today and decision not in ('Expired','Closed')) as new_open,
 count(*) filter(where today and decision like 'Verify%') as new_review
from public.discovery;

create or replace view public.source_yield with (security_invoker=true) as
select o.source,count(distinct d.id) as total,
 count(distinct d.id) filter(where d.decision='Eligible') as eligible,
 count(distinct d.id) filter(where d.decision='Eligible' and d.score>=70) as strong,
 count(distinct d.id) filter(where o.data->>'rule' not in ('Outside scope','Internship')) as relevant
from public.job_origins o join public.ranked_discovery d on d.id=o.job_id group by o.source;
revoke all on public.discovery_health,public.discovery_cohorts from public,anon;
grant select on public.discovery_health,public.discovery_cohorts to authenticated;
