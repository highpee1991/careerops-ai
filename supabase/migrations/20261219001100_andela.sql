-- Promote only the matching offline seed, preserving owner edits.
create function public.board_review() returns trigger language plpgsql set search_path='' as $$
begin
 if new.name='Andela' and new.provider is null and new.careers is null then
  new.provider:='ashby';
  new.slug:='andela';
  new.evidence:='https://www.andela.com/for-talent';
  new.careers:='https://jobs.ashbyhq.com/andela';
  new.website:='https://www.andela.com';
  new.verified_at:='2026-12-19T00:00:00Z';
  new.enabled:=true;
 elsif new.name='Kuda' and new.careers is null then
  new.careers:='https://apply.workable.com/kuda/';
  new.evidence:='https://www.kuda.com/careers/';
 end if;
 return new;
end $$;
revoke execute on function public.board_review() from public,anon,authenticated;
create trigger reviewed_boards before insert on public.employers for each row execute function public.board_review();
create trigger initial_boards before update on public.employers for each row execute function public.board_review();
update public.employers set name=name where name in ('Andela','Kuda') and notes is null and evidence is null;
drop trigger initial_boards on public.employers;

create view public.provider_trends with (security_invoker=true) as
with recent as (
 select *,row_number() over(partition by source order by started_at desc) seq
 from public.source_runs where finished_at is not null
)
select source,count(*) scans,count(*) filter(where outcome='failed') failures,
 sum((metrics->>'new')::int) added,
 sum((metrics->>'known')::int) repeated,
 sum((metrics->'decisions'->>'Expired')::int) expired,
 sum((metrics->'decisions'->>'Incompatible location')::int) incompatible,
 sum((metrics->'decisions'->>'Eligible')::int) eligible,
 sum((metrics->>'strong')::int) strong
from recent where seq<=7 group by source;
revoke all on public.provider_trends from public,anon;
grant select on public.provider_trends to authenticated;
