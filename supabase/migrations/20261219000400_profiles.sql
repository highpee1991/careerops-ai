insert into storage.buckets(id,name,public,file_size_limit)
values ('career-masters','career-masters',false,1048576);
create policy master_read on storage.objects for select to authenticated using (
 bucket_id='career-masters' and (storage.foldername(name))[1]=auth.uid()::text
 and exists(select from public.app_owner));
create policy master_insert on storage.objects for insert to authenticated with check (
 bucket_id='career-masters' and (storage.foldername(name))[1]=auth.uid()::text
 and exists(select from public.app_owner));

create table public.profile_versions(
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null default auth.uid() references public.app_owner(owner_id),
 created_at timestamptz not null default clock_timestamp(),
 parent_id uuid, master text not null, digest text not null,
 facts jsonb not null check(jsonb_typeof(facts)='array' and jsonb_array_length(facts) between 1 and 300),
 unique(owner_id,id), foreign key(owner_id,parent_id) references public.profile_versions(owner_id,id),
 check(master like owner_id::text||'/%')
);
create index latest_profile on public.profile_versions(owner_id,created_at desc);
create table public.job_matches(
 owner_id uuid not null default auth.uid(),profile_id uuid not null,job_id uuid not null,
 revision text not null, rubric text not null, score int check(score between 1 and 100),
 report jsonb not null, created_at timestamptz not null default clock_timestamp(),
 primary key(owner_id,profile_id,job_id,revision,rubric),
 foreign key(owner_id,profile_id) references public.profile_versions(owner_id,id),
 foreign key(owner_id,job_id) references public.vacancies(owner_id,id)
);
alter table public.profile_versions enable row level security;
alter table public.job_matches enable row level security;
revoke all on public.profile_versions, public.job_matches from anon,authenticated;
grant select,insert on public.profile_versions,public.job_matches to authenticated;
create policy private_profiles on public.profile_versions to authenticated
 using(owner_id=auth.uid() and exists(select from public.app_owner))
 with check(owner_id=auth.uid() and exists(select from public.app_owner));
create policy private_matches on public.job_matches to authenticated
 using(owner_id=auth.uid() and exists(select from public.app_owner))
 with check(owner_id=auth.uid() and exists(select from public.app_owner));
create view public.current_profile with (security_invoker=true) as
 select * from public.profile_versions order by created_at desc,id desc limit 1;

create view public.ranked_discovery with (security_invoker=true) as
 select d.*,r.revision,m.score,m.report,m.rubric,m.profile_id
 from public.discovery d
 cross join lateral (select encode(sha256(convert_to(d.current_data::text,'UTF8')),'hex') as revision) r
 left join lateral (
 select jm.* from public.job_matches jm join public.current_profile p on p.id=jm.profile_id
 where jm.job_id=d.id and jm.revision=r.revision and d.decision='Eligible'
 order by jm.created_at desc limit 1
 ) m on true;
revoke all on public.current_profile,public.ranked_discovery from public,anon;
grant select on public.current_profile,public.ranked_discovery to authenticated;
