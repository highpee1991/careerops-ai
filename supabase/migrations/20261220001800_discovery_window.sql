-- Resolve the same owner preference as the publication-window selector.
-- RLS limits current_profile. No source timestamps or profile data are rewritten.
create function public.publication_days() returns integer
language sql stable security invoker set search_path='' as $$
 select coalesce((
   select (preferences->>'days')::integer
   from public.current_profile
   where jsonb_typeof(preferences->'days')='number'
     and preferences->>'days' in ('1','3','7','14','21','30')
 ),14)
$$;
revoke all on function public.publication_days() from public,anon;
grant execute on function public.publication_days() to authenticated;

-- Use elapsed hours even across DST changes. The uncorrelated subquery is
-- evaluated once per statement. Expired is the legacy age bucket, never closure.
-- Prior Ashby publication contradicts freshness but cannot establish original age.
create or replace view public.discovery with (security_invoker=true) as
select v.*, (v.first_seen_at at time zone 'Africa/Lagos')::date=(now() at time zone 'Africa/Lagos')::date as today,
 o.sources, o.current_data,
 case when o.closed then 'Closed'
 when o.conflict and o.excluded is null then 'Verify date'
 when v.latest < now() - (select public.publication_days()) * interval '24 hours' then 'Expired'
 when o.excluded is not null then o.excluded
 when exists (
   select 1 from public.job_origins original
   where original.owner_id=v.owner_id and original.job_id<>v.id
   and (original.source like 'greenhouse:%' or original.source like 'ashby:%')
   and lower(original.data->>'company')=lower(o.current_data->>'company')
   and lower(original.data->>'title')=lower(o.current_data->>'title')
   and length(o.current_data->>'description')>=500
   and ((original.source like 'greenhouse:%'
         and md5(original.data->>'description')=md5(o.current_data->>'description')
         and original.data->>'description'=o.current_data->>'description'
         and (original.data->>'late')::timestamptz<v.earliest)
     or (original.source like 'ashby:%'
         and (original.data->>'updated')::timestamptz<v.earliest
         and length(regexp_replace(lower(o.current_data->>'description'),'[^[:alnum:]]','','g'))>=500
         and regexp_replace(lower(original.data->>'description'),'[^[:alnum:]]','','g')
           =regexp_replace(lower(o.current_data->>'description'),'[^[:alnum:]]','','g')))
   and lower(original.data->>'location') in ('home based - worldwide','worldwide','anywhere','remote, global')
   and lower(o.current_data->>'location') in ('home based - worldwide','worldwide','anywhere','remote, global')
   and not exists (select from public.job_origins own where own.job_id=v.id
                   and (own.source like 'greenhouse:%' or own.source like 'ashby:%'))
 ) then 'Verify date'
 when v.earliest is null or v.latest is null or v.earliest < now() - (select public.publication_days()) * interval '24 hours' or v.latest>now() then 'Verify date'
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

create or replace view public.search_counts with (security_invoker=true) as
select count(*) filter(where decision='Eligible') as active,
 count(*) filter(where decision='Eligible' and coverage>=70) as strong,
 count(*) filter(where decision like 'Verify%') as review,
 count(*) filter(where decision like 'Verify%' and coverage>=70) as promising,
 count(*) filter(where today and decision='Eligible') as today,count(*) as total,
 count(*) filter(where decision='Eligible' and not today) as previous,
 count(*) filter(where decision='Eligible' and score>=70) as high_fit,
 count(*) filter(where decision='Eligible' and score is not null) as scored,
 count(*) filter(where decision='Verify date') as dates,
 count(*) filter(where decision in ('Verify restrictions','Verify location')) as geography,
 count(*) filter(where decision='Expired') as expired,
 count(*) filter(where decision not like 'Verify%' and decision not in ('Eligible','Expired')) as excluded,
 (select count(*) from public.employers where enabled) as boards,
 (select count(*) from public.employers) as registry,
 (select public.publication_days()) as publication_days
from public.job_search;



create or replace view public.employer_activity with (security_invoker=true) as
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
 count(distinct d.id) filter(where d.decision not in ('Verify date','Closed') and d.earliest>=now() - (select public.publication_days()) * interval '24 hours' and d.latest<=now()) fresh,
 count(distinct d.id) filter(where d.decision='Eligible') eligible,
 count(distinct d.id) filter(where d.decision='Eligible' and d.score>=70) relevant
 from public.job_origins o join public.ranked_discovery d on d.id=o.job_id
 where o.source=e.provider||':'||e.slug
) q;


create or replace function public.run_quality(run_id uuid) returns jsonb language sql security invoker set search_path='' as $$
 with observed as (
 select distinct d.id,d.decision,d.earliest,d.latest,d.first_seen_at>=r.started_at as novel,d.score
 from public.source_runs r join public.job_origins o on o.source=r.source and o.last_seen_at>=r.started_at
 join public.ranked_discovery d on d.id=o.job_id
 where r.id=run_id and r.outcome='running'
 )
 select jsonb_build_object('unique',count(*),'new',count(*) filter(where novel),
 'known',count(*) filter(where not novel),'unknown',count(*) filter(where earliest is null),
 'fresh',count(*) filter(where decision not in ('Verify date','Closed') and earliest>=now() - (select public.publication_days()) * interval '24 hours' and latest<=now()),
 'scored',count(score),'strong',count(*) filter(where score>=70),
 'decisions',(select jsonb_object_agg(decision,n) from (select decision,count(*) n from observed group by decision) q))
 from observed
$$;
