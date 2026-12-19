create or replace view public.source_health with (security_invoker=true) as
select distinct on(source) * from public.source_runs order by source,started_at desc;

create view public.discovery_filters with (security_invoker=true) as
select j.*,
 (select string_agg(o.source,',') from public.job_origins o where o.job_id=j.id) as providers,
 j.current_data->>'company' as employer, j.current_data->>'title' as title,
 j.current_data->>'location' as location,
 case when concat_ws(' ',j.current_data->>'location',j.current_data->>'title') ~* '\yhybrid\y' then 'Hybrid'
 when j.current_data->>'remote'='true' or j.current_data->>'location' ~* '\yremote\y' then 'Remote'
 when j.current_data->>'location' ~* '\yon[ -]?site\y' then 'Onsite' else 'Unspecified' end as mode,
 coalesce(lower(substring(j.current_data->>'title' from '(?i)\y(junior|associate|intermediate|mid|senior|lead|staff|principal)\y')),'unspecified') as experience,
 case when j.current_data->>'title' ~* 'support|administrator|finops|consultant|systems? engineer|deployment|technical operations' then 'Adjacent'
 when j.current_data->>'title' ~* 'developer|software|automation engineer|integration' then 'Transferable'
 else 'Primary' end as category,
 coalesce((select status from public.application_events a where a.job_id=j.id order by created_at desc limit 1),'untracked') as application
from public.job_search j;
revoke all on public.discovery_filters from public,anon;
grant select on public.discovery_filters to authenticated;

create view public.employer_activity with (security_invoker=true) as
select e.*,h.last_success,h.last_failure,h.failure,
 q.total,q.fresh,q.eligible,q.relevant
from public.employers e
cross join lateral (
 select max(finished_at) filter(where outcome='success') last_success,
 max(started_at) filter(where outcome='failed') last_failure,
 (array_agg(detail order by started_at desc) filter(where outcome='failed'))[1] failure
 from public.source_runs where source=e.provider||':'||e.slug
) h
cross join lateral (
 select count(distinct d.id) total,
 count(distinct d.id) filter(where d.earliest>=now()-interval '168 hours' and d.latest<=now()) fresh,
 count(distinct d.id) filter(where d.decision='Eligible') eligible,
 count(distinct d.id) filter(where d.decision='Eligible' and d.score>=70) relevant
 from public.job_origins o join public.ranked_discovery d on d.id=o.job_id
 where o.source=e.provider||':'||e.slug
) q;
revoke all on public.employer_activity from public,anon;
grant select on public.employer_activity to authenticated;
