-- Only promote the untouched research seed. Keep owner edits and pauses.
create function public.review_jumia_seed() returns trigger language plpgsql set search_path='' as $$
begin
 if new.name='Jumia' and new.provider is null and new.slug is null
    and new.careers is null and new.evidence is null and new.notes is null
    and new.website is null and new.verified_at is null
    and new.priority=50 and new.hours=6 and not new.enabled then
  new.provider:='greenhouse';
  new.slug:='jumia';
  new.evidence:='https://group.jumia.com/careers?location=nigeria';
  new.careers:='https://job-boards.greenhouse.io/jumia';
  new.website:='https://group.jumia.com';
  new.verified_at:='2026-12-19T20:22:00Z';
  new.enabled:=true;
 end if;
 return new;
end $$;
revoke execute on function public.review_jumia_seed() from public,anon,authenticated;
create trigger jumia_seed before insert on public.employers for each row execute function public.review_jumia_seed();
create trigger initial_jumia before update on public.employers for each row execute function public.review_jumia_seed();
update public.employers set name=name where identity_key='jumia' and not exists(
 select 1 from public.employers b where b.provider='greenhouse' and b.slug='jumia'
 and b.owner_id=employers.owner_id
);
drop trigger initial_jumia on public.employers;
