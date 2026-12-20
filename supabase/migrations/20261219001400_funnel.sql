-- An identical employer posting with an older date invalidates an aggregator's freshness claim.
-- Keep distinct application records intact until a human resolves identity.
create index origin_body_lookup on public.job_origins(owner_id,md5(data->>'description')) where source like 'greenhouse:%';
create or replace view public.discovery with (security_invoker=true) as
select v.*, (v.first_seen_at at time zone 'Africa/Lagos')::date=(now() at time zone 'Africa/Lagos')::date as today,
 o.sources, o.current_data,
 case when o.closed then 'Closed'
 when v.latest < now()-interval '168 hours' then 'Expired'
 when o.excluded is not null then o.excluded
 when exists (
   select 1 from public.job_origins original
   where original.owner_id=v.owner_id and original.job_id<>v.id
   and original.source like 'greenhouse:%'
   and lower(original.data->>'company')=lower(o.current_data->>'company')
   and lower(original.data->>'title')=lower(o.current_data->>'title')
   and length(o.current_data->>'description')>=500
   and md5(original.data->>'description')=md5(o.current_data->>'description')
   and original.data->>'description'=o.current_data->>'description'
   and (original.data->>'late')::timestamptz<v.earliest
   and lower(original.data->>'location') in ('home based - worldwide','worldwide','anywhere','remote, global')
   and lower(o.current_data->>'location') in ('home based - worldwide','worldwide','anywhere','remote, global')
   and o.sources->0->>'source' not like 'greenhouse:%'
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
 (select count(*) from public.employers) as registry
from public.job_search;

create view public.source_yield with (security_invoker=true) as
select o.source,count(distinct d.id) as total,
 count(distinct d.id) filter(where d.decision='Eligible') as eligible,
 count(distinct d.id) filter(where d.decision='Eligible' and d.score>=70) as strong
from public.job_origins o join public.ranked_discovery d on d.id=o.job_id group by o.source;
revoke all on public.source_yield from public,anon;
grant select on public.source_yield to authenticated;

-- Only untouched research seeds can receive reviewed metadata.
create function public.africa_inventory() returns trigger language plpgsql set search_path='' as $$
begin
 if new.notes is not null or new.enabled or new.verified_at is not null or new.priority<>50 then return new; end if;
 if new.name='Paystack' and new.provider='greenhouse' and new.slug='paystack'
 and new.careers='https://job-boards.greenhouse.io/paystack' then
   new.provider:='teamtailor';
   new.careers:='https://careers.paystack.com/jobs';
   new.evidence:='https://careers.paystack.com/jobs';
   new.verified_at:='2026-12-19T20:56:00Z';
   new.enabled:=true;
   new.hours:=12;
   new.priority:=90;
 elsif new.provider is null and new.careers is null and new.evidence is null then
   new.careers:=case new.name
     when 'MTN Nigeria' then 'https://www.mtn.ng/careers-home/'
     when 'FirstBank' then 'https://firstbankgroup.com/ng/home/careers/'
     when 'Flutterwave' then 'https://www.flutterwave.com/ng/careers'
   end;
   if new.careers is not null then new.evidence:=new.careers; new.priority:=85; end if;
 end if;
 return new;
end $$;
revoke execute on function public.africa_inventory() from public,anon,authenticated;
create trigger regional_seed before insert on public.employers for each row execute function public.africa_inventory();
create trigger regional_update before update on public.employers for each row execute function public.africa_inventory();
update public.employers set name=name where name in ('Paystack','FirstBank','Flutterwave','MTN Nigeria');
drop trigger regional_update on public.employers;

create view public.employer_review with(security_invoker=true) as
select e.*,case when enabled then 'Reviewed board'
 when verified_at is not null then 'Paused by owner'
 when careers is not null then 'Manual only / automated access pending review'
 when evidence is not null then 'Candidate / verify employer and board'
 else 'Research pending / official careers page unverified' end as reason
from public.employer_activity e;
revoke all on public.employer_review from public,anon;
grant select on public.employer_review to authenticated;
