-- Comparison does not grant eligibility or unlock packets.
create or replace view public.personal_jobs with (security_invoker=true) as
select j.*, case when m.rubric is not null then m.score else j.score end as match_score,
 case when m.rubric is not null then m.report else j.report end as match_report,
 coalesce(m.rubric,j.rubric) as match_rubric,
 exists(select from public.job_origins o where o.job_id=j.id and o.source='manual') as imported,
 (select count(*) from public.job_origins o where o.job_id=j.id)=1
 and j.providers='manual' as editable
from public.job_browser j
left join lateral (
 select x.score,x.report,x.rubric from public.job_matches x join public.current_profile p on p.id=x.profile_id
 where x.job_id=j.id and x.revision=j.revision and x.rubric like 'v1:mock:%'
 order by x.selected_at desc,x.created_at desc limit 1
) m on true;
revoke all on public.personal_jobs from public,anon;
grant select on public.personal_jobs to authenticated;

-- Keep the original job ID, first-seen timestamp, event log and source revisions.
create or replace function public.save_personal_job(item jsonb, target uuid, expected text)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare
 found_id uuid; old public.job_origins%rowtype; duplicate boolean:=false;
begin
 if not exists(select from public.app_owner) then raise exception 'Owner required'; end if;
 perform pg_advisory_xact_lock(hashtext(auth.uid()::text));
 perform pg_advisory_xact_lock(hashtextextended(auth.uid()::text,42));
 if target is null then
  -- A saved link must not overwrite an existing feed record or its publication evidence.
  select (array_agg(distinct job_id))[1] into found_id from public.job_origins
   where data->>'canonical'=item->>'canonical'
    or (source='manual' and external_id=item->>'external_id')
    or public.vacancy_links(data) && public.vacancy_links(item)
   having count(distinct job_id)=1;
  duplicate:=found_id is not null;
  if not duplicate then
   perform public.record_listings('manual',jsonb_build_array(item));
   select job_id into strict found_id from public.job_origins where source='manual' and external_id=item->>'external_id';
   duplicate:=(select count(*)>1 from public.job_origins where job_id=found_id);
  end if;
 else
  select * into strict old from public.job_origins where job_id=target and source='manual' for update;
  if old.data->>'canonical' is distinct from item->>'canonical' or encode(sha256(convert_to(old.data::text,'UTF8')),'hex') is distinct from expected
   or (select count(*) from public.job_origins where job_id=target)<>1
   or exists(select from public.job_origins where job_id<>target and
       (data->>'canonical'=item->>'canonical' or (source='manual' and external_id=item->>'external_id')))
   then raise exception 'Refresh job or check duplicate';end if;
  found_id:=target;
  item:=jsonb_set(item,'{external_id}',to_jsonb(old.external_id));
  update public.job_origins set data=item where job_id=target and source='manual';
  insert into public.job_versions(source,external_id,data) values('manual',old.external_id,item);
  update public.vacancies set identity_key=item->>'identity',canonical_url=item->>'canonical',
    earliest=(item->>'early')::timestamptz,latest=(item->>'late')::timestamptz where id=target;
 end if;
 if not exists(select from public.application_events where job_id=found_id) then
  insert into public.application_events(job_id,status) values(found_id,'saved');
 end if;
 return jsonb_build_object('job',found_id,'duplicate',duplicate);
end $$;
revoke all on function public.save_personal_job(jsonb,uuid,text) from public,anon;
grant execute on function public.save_personal_job(jsonb,uuid,text) to authenticated;
