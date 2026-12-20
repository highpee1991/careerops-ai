-- Retain the existing owner, master, facts, policies and append-only history.
alter table public.profile_versions add column preferences jsonb not null default '{}'
 check (jsonb_typeof(preferences)='object' and octet_length(preferences::text)<=16000);
create or replace view public.current_profile with (security_invoker=true) as
 select * from public.profile_versions order by created_at desc,id desc limit 1;

-- Two tabs cannot append conflicting successors to one snapshot.
create function public.check_profile_parent() returns trigger language plpgsql set search_path='' as $$
begin
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(new.owner_id::text,17));
 if new.parent_id is distinct from (select id from public.profile_versions
    where owner_id=new.owner_id order by created_at desc,id desc limit 1)
 then raise exception 'Stale profile version'; end if;
 new.created_at:=clock_timestamp();
 return new;
end $$;
revoke execute on function public.check_profile_parent() from public,anon,authenticated;
create trigger profile_version_parent before insert on public.profile_versions
 for each row execute function public.check_profile_parent();
