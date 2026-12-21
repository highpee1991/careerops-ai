-- Compare bounded, recognized public requisition links only. Keep query IDs
-- on Indeed and reject redirects, generic landing pages and unknown hosts.
create function public.vacancy_links(item jsonb) returns text[]
language sql immutable security invoker set search_path='' as $$
 with links(url) as (
  select item->>'canonical' union all select item->>'url'
  union all select item#>>'{provider_details,original_url}'
  union all select opt->>'link' from jsonb_array_elements(
    case when jsonb_typeof(item#>'{provider_details,apply_options}')='array'
    then item#>'{provider_details,apply_options}' else '[]'::jsonb end
  ) with ordinality as options(opt,n) where n<=50
 ), keys as (
  select case
   when url ~ '^https://((www|ng)\.)?linkedin\.com/(comm/)?jobs/view/([a-zA-Z0-9-]+-)?[0-9]+/?([?#]|$)'
    then 'linkedin/'||substring(split_part(split_part(url,'?',1),'#',1) from '([0-9]+)/?$')
   when url ~ '^https://((www|ng)\.)?indeed\.com/viewjob\?' and url !~ '[?&]jk=.*&jk='
    then 'indeed/'||substring(split_part(url,'#',1) from '[?&]jk=([a-zA-Z0-9_-]{4,64})(?:&|$)')
   when url ~ '^https://((www|ng)\.)?(jobberman\.com/listings|myjobmag\.com/job)/[a-zA-Z0-9_-]+/?([?#]|$)'
    then regexp_replace(rtrim(split_part(split_part(url,'?',1),'#',1),'/'),'^https://((www|ng)\.)?','')
   when url ~ '^https://((job-boards|boards)(\.eu)?\.greenhouse\.io/[a-zA-Z0-9_-]+/jobs/[0-9]+|jobs\.ashbyhq\.com/[a-zA-Z0-9_-]+/[a-fA-F0-9-]{36}|jobs\.lever\.co/[a-zA-Z0-9_-]+/[a-fA-F0-9-]{36})/?([?#]|$)'
    then rtrim(split_part(split_part(url,'?',1),'#',1),'/')
   end as key from links
 )
 select array(select distinct key from keys where key is not null)
$$;
revoke all on function public.vacancy_links(jsonb) from public,anon;
grant execute on function public.vacancy_links(jsonb) to authenticated;

create or replace function public.record_listings(provider text, items jsonb)
returns void language plpgsql security invoker set search_path='' as $$
declare j jsonb; target uuid; old_data jsonb; ext text;
begin
 if not exists(select from public.app_owner) then raise exception 'Owner required'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtext(auth.uid()::text));
 perform pg_advisory_xact_lock(hashtextextended(auth.uid()::text,42));
 for j in select * from jsonb_array_elements(items) loop
  ext:=j->>'external_id';
  select job_id,data into target,old_data from public.job_origins where source=provider and external_id=ext;
  -- An exact, manually checked employer ID can connect a syndicated URL.
  -- Never merge on a similar title alone or when two records claim the ID.
  if target is null and provider like 'greenhouse:%' then
   select (array_agg(distinct c.job_id))[1] into target
    from public.vacancy_checks c join public.vacancies v on (v.id,v.owner_id)=(c.job_id,c.owner_id)
    where c.board=provider and c.requisition=ext and v.identity_key=j->>'identity'
    having count(distinct c.job_id)=1;
  end if;
  if target is null then
   -- Every match requires normalized company, title and location. An application
   -- option can connect different source URLs, but a shared title alone cannot.
   select (array_agg(distinct v.id))[1] into target from public.vacancies v
    where v.owner_id=auth.uid() and v.identity_key=j->>'identity'
    and (v.canonical_url=j->>'canonical' or exists(
      select from public.job_origins o where o.job_id=v.id and o.owner_id=v.owner_id
      and o.source<>provider and (
        (length(j->>'description')>=100 and o.data->>'description'=j->>'description')
        or public.vacancy_links(o.data) && public.vacancy_links(j))))
    having count(distinct v.id)=1;
  end if;
  if target is null then
   insert into public.vacancies(identity_key,canonical_url) values(j->>'identity',j->>'canonical') returning id into target;
  end if;
  update public.vacancies set last_seen_at=now(),
   earliest=least(earliest,(j->>'early')::timestamptz),latest=least(latest,(j->>'late')::timestamptz)
   where id=target;
  insert into public.job_origins(source,external_id,job_id,data) values(provider,ext,target,j)
   on conflict(owner_id,source,external_id) do update set last_seen_at=now(),data=excluded.data;
  if old_data is distinct from j then
   insert into public.job_versions(source,external_id,data) values(provider,ext,j);
  end if;
 end loop;
end $$;

-- Do not replace a richer listing or its fit assessment with an alert stub.
create or replace view public.discovery with (security_invoker=true) as
select v.*, (v.first_seen_at at time zone 'Africa/Lagos')::date=(now() at time zone 'Africa/Lagos')::date as today,
 o.sources, o.current_data,
 case when o.closed then 'Closed'
 when o.conflict and o.excluded is null then 'Verify date'
 when v.latest < now() - (select public.publication_days()) * interval '24 hours' then 'Expired'
 when o.excluded is not null then o.excluded
 when exists (
   select 1 from public.job_origins original
   where original.owner_id=v.owner_id and original.job_id<>v.id
   and (original.source like 'greenhouse:%' or original.source like 'ashby:%')
   and lower(original.data->>'company')=lower(o.current_data->>'company')
   and lower(original.data->>'title')=lower(o.current_data->>'title')
   and length(o.current_data->>'description')>=500
   and ((original.source like 'greenhouse:%'
         and md5(original.data->>'description')=md5(o.current_data->>'description')
         and original.data->>'description'=o.current_data->>'description'
         and (original.data->>'late')::timestamptz<v.earliest)
     or (original.source like 'ashby:%'
         and (original.data->>'updated')::timestamptz<v.earliest
         and length(regexp_replace(lower(o.current_data->>'description'),'[^[:alnum:]]','','g'))>=500
         and regexp_replace(lower(original.data->>'description'),'[^[:alnum:]]','','g')
           =regexp_replace(lower(o.current_data->>'description'),'[^[:alnum:]]','','g')))
   and lower(original.data->>'location') in ('home based - worldwide','worldwide','anywhere','remote, global')
   and lower(o.current_data->>'location') in ('home based - worldwide','worldwide','anywhere','remote, global')
   and not exists (select from public.job_origins own where own.job_id=v.id
                   and (own.source like 'greenhouse:%' or own.source like 'ashby:%'))
 ) then 'Verify date'
 when v.earliest is null or v.latest is null or v.earliest < now() - (select public.publication_days()) * interval '24 hours' or v.latest>now() then 'Verify date'
 when o.review is not null then o.review else 'Eligible' end as decision
from public.vacancies v cross join lateral (
 select jsonb_agg(jsonb_build_object('source',source,'url',data->>'url','posted',data->>'posted','updated',data->>'updated','location',data->>'location','restrictions',data->>'restrictions') order by source) as sources,
 (jsonb_agg(data order by (source='gmail'),last_seen_at desc,source)->0) as current_data,
 (select max((h.data->>'early')::timestamptz)>min((h.data->>'late')::timestamptz)
  from public.job_versions h join public.job_origins r using(owner_id,source,external_id)
  where r.job_id=v.id) as conflict,
 bool_or((data->>'closed')::boolean or coalesce((data->>'expiry')::timestamptz<=now(),false)) as closed,
 min(data->>'rule') filter(where (source<>'gmail'
    or data->>'rule' in ('Internship','Incompatible location')
    or not exists(select from public.job_origins richer where richer.job_id=v.id and richer.source<>'gmail'))
    and data->>'rule' not in ('Eligible','Verify location','Verify restrictions')) as excluded,
 min(data->>'rule') filter(where (source<>'gmail'
    or data->>'rule' in ('Internship','Incompatible location')
    or not exists(select from public.job_origins richer where richer.job_id=v.id and richer.source<>'gmail'))
    and data->>'rule' like 'Verify%') as review
 from public.job_origins where job_id=v.id
) o where o.current_data is not null;

-- Count new vacancy IDs separately from new origins. Ignore replayed messages.
create function public.record_alerts(items jsonb) returns jsonb
language plpgsql security invoker set search_path='' as $$
declare pending jsonb; prior bigint;
begin
 if not exists(select from public.app_owner) then raise exception 'Owner required'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtext(auth.uid()::text));
 perform pg_advisory_xact_lock(hashtextextended(auth.uid()::text,42));
 if jsonb_array_length(items)>500 then raise exception 'Alert batch too large'; end if;
 select count(*) into prior from public.vacancies where owner_id=auth.uid();
 select coalesce(jsonb_agg(j),'[]'::jsonb) into pending from (
   select distinct on (item->>'external_id') item as j from jsonb_array_elements(items) item
   where not exists(select from public.job_origins o where o.owner_id=auth.uid()
     and o.source in ('manual','gmail') and o.external_id=item->>'external_id')
 ) candidates;
 perform public.record_listings('gmail',pending);
 return jsonb_build_object('origins',jsonb_array_length(pending),
   'added',(select count(*) from public.vacancies where owner_id=auth.uid())-prior);
end $$;
revoke all on function public.record_alerts(jsonb) from public,anon;
grant execute on function public.record_alerts(jsonb) to authenticated;
