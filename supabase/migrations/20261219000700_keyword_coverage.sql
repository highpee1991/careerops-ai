-- Lexical overlap is independent from evidence-backed fit and eligibility.
create table public.keyword_comparisons(
 owner_id uuid not null default auth.uid(),
 profile_id uuid not null,job_id uuid not null, revision text not null,
 coverage integer check(coverage between 0 and 100), present text[] not null, missing text[] not null,
 primary key(owner_id,profile_id,job_id,revision),
 foreign key(owner_id,profile_id) references public.profile_versions(owner_id,id),
 foreign key(owner_id,job_id) references public.vacancies(owner_id,id)
);
alter table public.keyword_comparisons enable row level security;
revoke all on public.keyword_comparisons from anon,authenticated;
grant select,insert,update on public.keyword_comparisons to authenticated;
create policy own_comparisons on public.keyword_comparisons to authenticated
 using(owner_id=auth.uid() and exists(select from public.app_owner))
 with check(owner_id=auth.uid() and exists(select from public.app_owner));

create view public.job_search with (security_invoker=true) as
 select d.*,k.coverage,k.present,k.missing from public.ranked_discovery d
 left join public.keyword_comparisons k on k.job_id=d.id and k.revision=d.revision
 and k.profile_id=(select id from public.current_profile)
 and (d.decision='Eligible' or d.decision like 'Verify%');
create view public.search_counts with (security_invoker=true) as
 select count(*) filter(where decision='Eligible') as active,
 count(*) filter(where decision='Eligible' and coverage>=70) as strong,
 count(*) filter(where decision like 'Verify%') as review,
 count(*) filter(where decision like 'Verify%' and coverage>=70) as promising,
 count(*) filter(where today) as today, count(*) as total
 from public.job_search;
revoke all on public.job_search,public.search_counts from public,anon;
grant select on public.job_search,public.search_counts to authenticated;
