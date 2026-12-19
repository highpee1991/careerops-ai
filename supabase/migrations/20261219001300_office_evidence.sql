-- Correct cached Greenhouse decisions without advancing last_seen_at.
-- Keep the original job_versions and append only changed rule snapshots.
with classified as (
 select owner_id,source,external_id,
 case when data->>'title' ~* '\y(accounting|alliances|partnerships manager)\y' then 'Outside scope'
 when lower(data->>'location') in ('hybrid','in-office','on-site','onsite')
 and data->>'description' !~* '\y(nigeria|lagos|abuja|worldwide|africa-wide)\y'
 and data->>'description' ~* '\yavailable locations?\s*[:-]\s*(austin, (tx|texas)|germany, sweden, amsterdam, lisbon, london)(\s+(about the role|job title|role summary)\y|$)'
 then 'Incompatible location' end as decision
 from public.job_origins where source='greenhouse:cloudflare'
 and data->>'rule' in ('Verify restrictions','Verify location')
), revised as (
 update public.job_origins o set data=jsonb_set(o.data,'{rule}',to_jsonb(c.decision))
 from classified c where c.decision is not null and o.owner_id=c.owner_id
 and o.source=c.source and o.external_id=c.external_id
 returning o.owner_id,o.source,o.external_id,o.data
)
insert into public.job_versions(owner_id,source,external_id,data)
select * from revised;
