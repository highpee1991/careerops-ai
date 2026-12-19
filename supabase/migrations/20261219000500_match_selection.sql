-- Selecting a previous rubric must not rewrite evidence or repeat a paid call.
alter table public.job_matches add column selected_at timestamptz not null default clock_timestamp();
grant update(selected_at) on public.job_matches to authenticated;
create or replace view public.ranked_discovery with (security_invoker=true) as
 select d.*,r.revision,m.score,m.report,m.rubric,m.profile_id
 from public.discovery d
 cross join lateral (select encode(sha256(convert_to(d.current_data::text,'UTF8')),'hex') as revision) r
 left join lateral (
 select jm.* from public.job_matches jm join public.current_profile p on p.id=jm.profile_id
 where jm.job_id=d.id and jm.revision=r.revision and d.decision='Eligible'
 order by jm.selected_at desc,jm.created_at desc limit 1
 ) m on true;
