-- Run only on a synthetic stack with an existing profile.
begin;
select set_config('request.jwt.claim.sub',(select owner_id::text from public.app_owner),true);
set local role authenticated;
do $$
declare prior public.current_profile%rowtype;
begin
 select * into strict prior from public.current_profile;
 insert into public.profile_versions(parent_id,master,digest,facts,preferences)
 values(prior.id,prior.master,prior.digest,prior.facts,'{"days":30}');
 if not exists(select 1 from public.current_profile where parent_id=prior.id
  and master=prior.master and facts=prior.facts and preferences->>'days'='30')
 then raise exception 'Snapshot mismatch'; end if;
 begin
  insert into public.profile_versions(parent_id,master,digest,facts)
  values(prior.id,prior.master,prior.digest,prior.facts);
  raise exception 'Stale insert accepted';
 exception when raise_exception then
  if sqlerrm <> 'Stale profile version' then raise; end if;
 end;
end $$;
select set_config('request.jwt.claim.sub',gen_random_uuid()::text,true);
do $$ begin
 if exists(select from public.current_profile) or exists(select from public.profile_versions)
 then raise exception 'Owner isolation failed'; end if;
end $$;
rollback;
