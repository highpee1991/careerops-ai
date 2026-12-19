create table public.app_owner (
  singleton boolean primary key default true check (singleton),
  owner_id uuid unique not null references auth.users(id)
);
alter table public.app_owner enable row level security;
revoke all on public.app_owner from anon, authenticated;
grant select on public.app_owner to authenticated;
grant select, insert on public.app_owner to service_role;
create policy own_identity on public.app_owner for select to authenticated
  using (owner_id = (select auth.uid()));

create table public.jobs (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references public.app_owner(owner_id),
  source_key text not null,
  title text not null,
  company text not null,
  location text not null,
  skills text[] not null,
  synthetic boolean not null default true check (synthetic),
  first_seen_at timestamptz not null default now(),
  unique (owner_id, source_key)
);
alter table public.jobs enable row level security;
revoke all on public.jobs from anon, authenticated;
grant select, insert, update on public.jobs to authenticated;
create policy owner_jobs on public.jobs to authenticated
  using (owner_id = (select auth.uid()))
  with check (owner_id = (select auth.uid()) and exists (select 1 from public.app_owner));

insert into storage.buckets (id, name, public)
values ('career-private', 'career-private', false);
create policy owner_files on storage.objects to authenticated
  using (bucket_id = 'career-private' and (storage.foldername(name))[1] = (select auth.uid())::text
    and exists (select 1 from public.app_owner))
  with check (bucket_id = 'career-private' and (storage.foldername(name))[1] = (select auth.uid())::text
    and exists (select 1 from public.app_owner));
