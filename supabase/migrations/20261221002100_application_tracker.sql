-- Status transitions remain append-only. A reminder belongs to one event.
alter table public.application_events drop constraint application_events_status_check,
 add constraint application_events_status_check check(status in
 ('saved','preparing','ready','applied','positive','interview','offer','rejected','withdrawn','archived')),
 add constraint event_owner unique(owner_id,id);

create table public.follow_ups(
 owner_id uuid not null default auth.uid(), event_id uuid primary key,
 due_on date not null, completed_at timestamptz,
 foreign key(owner_id,event_id) references public.application_events(owner_id,id)
);
alter table public.follow_ups enable row level security;
revoke all on public.follow_ups from public, anon, authenticated;
grant select,insert,update(due_on,completed_at) on public.follow_ups to authenticated;
create policy owner_follow_ups on public.follow_ups to authenticated
 using(owner_id=auth.uid() and exists(select from public.app_owner))
 with check(owner_id=auth.uid() and exists(select from public.app_owner));

create function public.set_follow_up(job uuid, event uuid, due date)
returns void language plpgsql security invoker set search_path='' as $$
declare current_event public.application_events%rowtype;
begin
 select * into strict current_event from public.application_events where job_id=job
 order by created_at desc,id desc limit 1;
 if current_event.id<>event or event is null or current_event.status in ('archived','withdrawn','rejected')
 then raise exception 'Inactive event'; end if;
 if due is null then
  update public.follow_ups set completed_at=now() where event_id=event and completed_at is null;
  if not found then raise exception 'No open reminder'; end if;
 else
  insert into public.follow_ups(event_id,due_on) values(event,due)
   on conflict(event_id) do update set due_on=excluded.due_on,completed_at=null;
 end if;
end $$;
revoke all on function public.set_follow_up(uuid,uuid,date) from public,anon;
grant execute on function public.set_follow_up(uuid,uuid,date) to authenticated;

create view public.application_tracker with (security_invoker=true) as
with latest as (
 select distinct on(job_id) job_id,id,status,created_at,
 min(created_at) filter(where submission_confirmed) over(partition by job_id) as applied_at
 from public.application_events order by job_id,created_at desc,id desc
)
select l.*,o.data->>'title' as title,o.data->>'company' as company,
 f.due_on,f.completed_at,
 case when f.completed_at is not null then 'Completed'
      when f.due_on < (now() at time zone 'Africa/Lagos')::date then 'Overdue'
      when f.due_on = (now() at time zone 'Africa/Lagos')::date then 'Due today'
      when f.due_on is not null then 'Scheduled' end as reminder
from latest l left join public.follow_ups f on f.event_id=l.id
left join lateral (select data from public.job_origins where job_id=l.job_id
 order by (source='gmail'),last_seen_at desc,source limit 1) o on true;

create view public.application_totals with (security_invoker=true) as
select (select count(*) from public.vacancies where first_seen_at>=now()-interval '168 hours') recent,
 count(*) tracked,count(applied_at) submitted,
 count(*) filter(where status='applied') waiting,
 count(*) filter(where status in ('positive','interview','offer')) positive,
 count(*) filter(where status='interview') interviews,count(*) filter(where status='offer') offers,
 count(*) filter(where status='rejected') rejected,count(*) filter(where status='withdrawn') withdrawn,
 count(*) filter(where reminder in ('Due today','Overdue')) due,
 count(*) filter(where reminder='Overdue') overdue
from public.application_tracker;

-- Location comes from the listing only. It never changes the decision.
create view public.job_browser with (security_invoker=true) as
select d.*,array_remove(array[
 case when location ~* '\y(nigeria|lagos|abuja|lekki|ikeja|port harcourt|ibadan|kano|enugu|benin city|kaduna|uyo|owerri)\y' then 'ng' end,
 case when location ~* '\y(uk|u\.k|united kingdom|great britain|england|wales|scotland|northern ireland)\y' then 'uk' end,
 case when location ~* '\y(us|usa|u\.s(\.a)?|united states( of america)?)\y' then 'us' end
],null) as countries from public.discovery_review d;
revoke all on public.application_tracker,public.application_totals,public.job_browser from public,anon;
grant select on public.application_tracker,public.application_totals,public.job_browser to authenticated;
