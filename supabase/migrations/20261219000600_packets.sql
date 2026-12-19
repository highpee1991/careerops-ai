insert into storage.buckets(id,name,public,file_size_limit)
values ('career-packets','career-packets',false,1048576);

create table public.application_packets(
 id uuid primary key,
 owner_id uuid not null default auth.uid(),
 job_id uuid not null, profile_id uuid not null,
 revision text not null, rubric text not null, template text not null,
 created_at timestamptz not null default clock_timestamp(),
 draft_id uuid, state text not null check (state in ('draft','ready')),
 automatic boolean not null default false,
 content jsonb not null, hashes jsonb,
 unique(owner_id,job_id,id),
 foreign key(owner_id,profile_id,job_id,revision,rubric)
 references public.job_matches(owner_id,profile_id,job_id,revision,rubric),
 foreign key(owner_id,job_id,draft_id) references public.application_packets(owner_id,job_id,id),
 check ((state='draft' and hashes is null) or
 (state='ready' and hashes is not null and hashes ?& array['pdf','docx'] and (automatic or draft_id is not null)))
);
create unique index one_export_per_draft on public.application_packets(owner_id,draft_id) where state='ready';
create index packet_history on public.application_packets(owner_id,job_id,created_at desc);

create table public.application_events(
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null default auth.uid(), job_id uuid not null,
 created_at timestamptz not null default clock_timestamp(),
 status text not null check(status in ('saved','preparing','ready','applied','interview','offer','rejected','archived')),
 note text not null default '' check(length(note)<=1000),
 submission_confirmed boolean not null default false,
 check((status='applied')=submission_confirmed),
 foreign key(owner_id,job_id) references public.vacancies(owner_id,id)
);
create index event_history on public.application_events(owner_id,job_id,created_at desc);
alter table public.application_packets enable row level security;
alter table public.application_events enable row level security;
revoke all on public.application_packets, public.application_events from anon,authenticated;
grant select,insert on public.application_packets,public.application_events to authenticated;
create policy own_packets on public.application_packets to authenticated
 using(owner_id=auth.uid() and exists(select from public.app_owner))
 with check(owner_id=auth.uid() and exists(select from public.app_owner) and exists(
 select from public.ranked_discovery d where d.id=application_packets.job_id
 and d.revision=application_packets.revision and d.profile_id=application_packets.profile_id
 and d.rubric=application_packets.rubric and d.decision='Eligible' and d.score is not null));
create policy own_events on public.application_events to authenticated
 using(owner_id=auth.uid() and exists(select from public.app_owner))
 with check(owner_id=auth.uid() and exists(select from public.app_owner));
create policy write_packet on storage.objects for insert to authenticated with check(
 bucket_id='career-packets' and (storage.foldername(name))[1]=auth.uid()::text
 and exists(select from public.app_owner));
create policy read_packet on storage.objects for select to authenticated using(
 bucket_id='career-packets' and exists(select from public.application_packets p
 where p.state='ready' and storage.objects.name in
 (p.owner_id::text||'/'||p.id::text||'.pdf',p.owner_id::text||'/'||p.id::text||'.docx')));

create function public.packet_limit() returns trigger language plpgsql security invoker set search_path='' as $$
begin
 if new.automatic then
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtext(auth.uid()::text));
  if (select count(*) from public.application_packets where automatic and
   (created_at at time zone 'Africa/Lagos')::date=(now() at time zone 'Africa/Lagos')::date)>=10 then
   raise exception 'Daily packet limit';
  end if;
 end if;
 return new;
end $$;
create trigger enforce_packet_limit before insert on public.application_packets for each row execute function public.packet_limit();
