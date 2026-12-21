begin;
select set_config('request.jwt.claim.sub',(select owner_id::text from public.app_owner),true);
set local role authenticated;
do $$
declare
 job uuid; ev uuid; s text; today date:=(now() at time zone 'Africa/Lagos')::date;
 baseline public.application_totals%rowtype;
begin
 select * into strict baseline from public.application_totals;
 perform public.record_listings('test-tracker','[{"external_id":"demo-us","identity":"demo-us","canonical":"https://example.org/us","location":"Remote, United States","rule":"Incompatible location"},{"external_id":"demo-uk","identity":"demo-uk","canonical":"https://example.org/uk","location":"Bristol, England, UK","rule":"Incompatible location"},{"external_id":"demo-ng","identity":"demo-ng","canonical":"https://example.org/ng","location":"Lagos, Nigeria","rule":"Eligible"}]');
 if (select count(*) from public.job_browser where providers='test-tracker' and
 ((countries @> array['us'] and decision='Incompatible location') or countries @> array['uk'] or countries @> array['ng']))<>3 then raise exception 'Country filtering';end if;
 select job_id into strict job from public.job_origins where source='test-tracker' and external_id='demo-ng';
 begin
  insert into public.application_events(job_id,status) values(job,'applied');
  raise exception 'Applied without confirmation';
 exception when check_violation then null; end;
 foreach s in array array['saved','preparing','ready','applied','applied','positive','interview','offer','rejected','withdrawn','archived'] loop
  insert into public.application_events(job_id,status,submission_confirmed) values(job,s,s='applied') returning id into ev;
  if not exists(select from public.application_tracker where job_id=job and status=s) then raise exception 'Status failure';end if;
  if s='applied' then
   perform public.set_follow_up(job,ev,today);
   perform public.set_follow_up(job,ev,today);
   if not exists(select from public.application_totals where submitted=baseline.submitted+1 and waiting=baseline.waiting+1 and due=baseline.due+1) then raise exception 'Duplicate total';end if;
   perform public.set_follow_up(job,ev,today-1);
   if not exists(select from public.application_tracker where job_id=job and reminder='Overdue') then raise exception 'Overdue';end if;
   perform public.set_follow_up(job,ev,null);
   if not exists(select from public.application_tracker where job_id=job and reminder='Completed') then raise exception 'Complete';end if;
   perform public.set_follow_up(job,ev,today+1);
   if not exists(select from public.application_tracker where job_id=job and reminder='Scheduled') then raise exception 'Reschedule';end if;
  end if;
  if s in ('positive','interview','offer') and not exists(select from public.application_totals where positive=baseline.positive+1 and waiting=baseline.waiting and due=baseline.due) then raise exception 'Double-counted';end if;
 end loop;
 if (select count(*) from public.application_events where job_id=job)<>11 or
 not exists(select from public.application_totals where tracked=baseline.tracked+1 and submitted=baseline.submitted+1 and positive=baseline.positive) then raise exception 'Lost history';end if;
end $$;
select set_config('request.jwt.claim.sub',gen_random_uuid()::text,true);
do $$begin
 if exists(select from public.application_tracker) or exists(select from public.follow_ups) or exists(select from public.application_totals where submitted>0) then raise exception 'Owner isolation';end if;
end $$;
rollback;
