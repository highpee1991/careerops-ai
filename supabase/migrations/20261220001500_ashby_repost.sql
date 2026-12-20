-- Prior Ashby publication contradicts freshness but cannot establish original age.
create or replace view public.discovery with (security_invoker=true) as
select v.*, (v.first_seen_at at time zone 'Africa/Lagos')::date=(now() at time zone 'Africa/Lagos')::date as today,
 o.sources, o.current_data,
 case when o.closed then 'Closed'
 when v.latest < now()-interval '168 hours' then 'Expired'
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
