begin;
select set_config('request.jwt.claim.sub',(select owner_id::text from public.app_owner),true);
set local role authenticated;
-- Synthetic, rollback-only configuration. Never depend on a user's saved window.
insert into public.profile_versions(parent_id,master,digest,facts,preferences)
values ((select id from public.current_profile), auth.uid()::text||'/window-fixture.txt',
 'fixture','[{"text":"Synthetic"}]','{}');
do $$
declare a jsonb:=jsonb_build_object('external_id','fixture-a','identity','fixture-Lagos','canonical','https://example.org/job','rule','Eligible','closed',false,'early',now()-interval '336 hours','late',now()-interval '336 hours');
 b jsonb; target uuid;
begin
 perform public.record_listings('test-a',jsonb_build_array(a,a));
 select job_id into strict target from public.job_origins where source='test-a';
 if (select count(*) from public.job_versions where source='test-a')<>1 or
 not exists(select from public.discovery where id=target and decision='Eligible' and today)
 then raise exception 'Replay or boundary'; end if;
 b:=a||jsonb_build_object('external_id','fixture-b','early',now(),'late',now());
 perform public.record_listings('test-b',jsonb_build_array(b));
 if not exists(select from public.discovery where id=target and decision='Verify date' and jsonb_array_length(sources)=2 and earliest=now()-interval '336 hours')
 then raise exception 'Repost'; end if;
 perform public.record_listings('test-b',jsonb_build_array(b||'{"identity":"fixture-Abuja","external_id":"fixture-c"}'));
 if (select count(distinct job_id) from public.job_origins where source='test-b')<>2 then raise exception 'Location merge'; end if;
 perform public.record_listings('test-a',jsonb_build_array(a||'{"closed":true}'));
 if not exists(select from public.discovery where id=target and decision='Closed') or
 (select count(*) from public.job_versions where source='test-a')<>2 then raise exception 'Closure';end if;
 a:=a||jsonb_build_object('title','Cloud Engineer','company','Example','location','Anywhere',
    'external_id','recent','canonical','https://example.org/recent','identity','recent',
    'description',repeat('Cloud engineering. ',50),'early',now(),'late',now());
 perform public.record_listings('test-a',jsonb_build_array(a));
 b:=a||jsonb_build_object('external_id','prior','canonical','https://example.org/prior',
    'identity','prior','location','Remote, Global','description',repeat('CLOUD engineering ',50),
    'early',null,'late',null,'updated',now()-interval '60 days');
 perform public.record_listings('ashby:example',jsonb_build_array(b));
 if not exists(select from public.discovery where current_data->>'external_id'='recent' and decision='Verify date')
 then raise exception 'Ashby conflicting earlier publication'; end if;
end $$;
-- First-seen and update timestamps are current even for the older listing.
do $$
declare
 item jsonb;
 n int;
 initial_active bigint;
 rid uuid;
begin
 if public.publication_days()<>14 then raise exception 'Default window'; end if;
 select active into initial_active from public.search_counts;
 insert into public.source_runs(source,outcome) values('window-test','running') returning id into rid;
 foreach n in array array[10,15,0] loop
  item:=jsonb_build_object('external_id','age-'||n,'identity','window-'||n,
    'canonical','https://example.org/window-'||n,'rule','Eligible','closed',false,
    'early',case when n>0 then now()-n*interval '24 hours' end,
    'late',case when n>0 then now()-n*interval '24 hours' end,'updated',now());
  perform public.record_listings('window-test',jsonb_build_array(item));
 end loop;
 if not exists(select from public.search_counts where active=initial_active+1 and publication_days=14)
 or not exists(select from public.discovery_filters where current_data->>'external_id'='age-10' and decision='Eligible')
 or not exists(select from public.discovery where current_data->>'external_id'='age-15' and decision='Expired' and today)
 or not exists(select from public.discovery where current_data->>'external_id'='age-0' and decision='Verify date')
 or not exists(select from public.source_yield where source='window-test' and eligible=1)
 or (public.run_quality(rid)->>'fresh')::int is distinct from 1
 then raise exception 'Original-date window or count mismatch'; end if;

 foreach n in array array[1,3,7,14,21,30] loop
  insert into public.profile_versions(parent_id,master,digest,facts,preferences)
  values ((select id from public.current_profile),auth.uid()::text||'/window-fixture.txt',
   'fixture','[{"text":"Synthetic"}]',jsonb_build_object('days',n));
  if not exists(select from public.search_counts where publication_days=n and active=(select count(*) from public.discovery where decision='Eligible'))
  or (public.run_quality(rid)->>'fresh')::int is distinct from (case when n<10 then 0 when n<15 then 1 else 2 end)
  or not exists(select from public.source_yield where source='window-test' and eligible=(case when n<10 then 0 when n<15 then 1 else 2 end))
  then raise exception 'Custom window %',n; end if;
 end loop;

 -- A conflicting republication must go to review even if the earliest date is old.
 perform public.record_listings('window-test',jsonb_build_array(
  item||jsonb_build_object('external_id','age-10','early',now()-interval '40 days','late',now()-interval '40 days')));
 if not exists(select from public.discovery where current_data->>'external_id'='age-10' and decision='Verify date')
 or (public.run_quality(rid)->>'fresh')::int is distinct from 1
 then raise exception 'Old conflicting date counted as fresh'; end if;
end $$;
do $$
declare
 item jsonb:=jsonb_build_object('identity','fixture-api-Lagos','canonical','https://example.org/api-job',
   'external_id','fixture-api-j','rule','Eligible','updated',now(),'closed',false);
 target uuid;
begin
 perform public.record_listings('jooble',jsonb_build_array(item,item));
 perform public.record_listings('serpapi',jsonb_build_array(item||'{"external_id":"fixture-api-s"}'));
 select job_id into strict target from public.job_origins where source='jooble' and external_id='fixture-api-j';
 if not exists(select from public.discovery where id=target and decision='Verify date'
   and jsonb_array_length(sources)=2 and sources @> '[{"source":"jooble"},{"source":"serpapi"}]')
 then raise exception 'Lost search attribution, duplicate vacancy or updated treated as posted'; end if;
 perform public.record_listings('jooble', jsonb_build_array(item||jsonb_build_object(
  'identity','fixture-pathway','external_id','fixture-pathway','rule','Verify fit',
  'early',now(),'late',now(),'opportunity',jsonb_build_object('category','Adjacent / pathway'))));
 if not exists(select from public.discovery_filters where decision='Verify fit'
   and current_data->'opportunity'->>'category'='Adjacent / pathway')
 then raise exception 'Uncertain fit bypassed review';end if;
 insert into public.source_runs(source,outcome,detail) values
 ('jooble','failed','Configuration needed'),('serpapi','success','');
 if not exists(select from public.discovery_health where source='jooble' and outcome='failed')
 or not exists(select from public.discovery_health where source='serpapi' and outcome='success')
 then raise exception 'Missing search source health'; end if;
end $$;
do $$
declare j jsonb:='{"identity":"fixture-employer","canonical":"https://example.org/origin","external_id":"fixture-review","rule":"Eligible","closed":false}';
 target uuid;
begin
 perform public.record_listings('jooble',jsonb_build_array(j));
 select job_id into strict target from public.job_origins where source='jooble' and external_id='fixture-review';
 insert into public.vacancy_checks(job_id,availability,evidence_url,board,requisition)
 values(target,'Form visible','https://job-boards.greenhouse.io/demo/jobs/123','greenhouse:demo','123');
 if not exists(select from public.discovery_review where id=target and availability='Form visible'
   and freshness='Date unknown' and decision='Verify date') then raise exception 'Unverified date promoted';end if;
 j:=j||jsonb_build_object('external_id','123','canonical','https://job-boards.greenhouse.io/demo/jobs/123',
    'early',now()-interval '45 days','late',now()-interval '45 days');
 perform public.record_listings('greenhouse:demo',jsonb_build_array(j));
 if not exists(select from public.discovery_review where id=target and availability='Form visible'
   and freshness='Outside window' and decision='Expired' and employer_date is not null
   and jsonb_array_length(sources)=2) then raise exception 'Employer match or age treated as closure';end if;
 perform public.record_listings('greenhouse:demo',jsonb_build_array(j||jsonb_build_object('early',now(),'late',now())));
 if not exists(select from public.discovery_review where id=target and freshness='Conflicting dates')
 then raise exception 'Date conflict ignored';end if;
 perform public.record_listings('greenhouse:demo',jsonb_build_array(j||'{"closed":true}'));
 if not exists(select from public.discovery_review where id=target and availability='Closed')
 then raise exception 'Closed listing marked open';end if;
end $$;
-- A single advert can appear under different public URLs. Preserve the
-- employer's data, distinct requisitions, weak evidence and replay safety.
do $$
declare
 alert jsonb:='{"identity":"fixture-alert","canonical":"https://www.linkedin.com/jobs/view/123456","external_id":"alert-1","rule":"Verify fit","closed":false}';
 employer jsonb:=alert||jsonb_build_object('canonical','https://job-boards.greenhouse.io/demo/jobs/99999','external_id','99999','rule','Eligible','early',now(),'late',now());
 search_result jsonb:=alert||'{"external_id":"serp-demo","canonical":"https://example.org/search/demo","rule":"Eligible","provider_details":{"apply_options":[{"link":"https://ng.linkedin.com/comm/jobs/view/demo-123456?tracking=x"},{"link":"https://job-boards.greenhouse.io/demo/jobs/99999?gh_src=x"}]}}';
 target uuid;
begin
 perform public.record_listings('greenhouse:demo',jsonb_build_array(employer));
 perform public.record_listings('serpapi',jsonb_build_array(search_result));
 perform public.record_listings('jooble',jsonb_build_array(search_result||'{"canonical":"https://example.org/job/jooble","external_id":"jooble-demo"}'));
 if public.record_alerts(jsonb_build_array(alert)) <> '{"origins":1,"added":0}'::jsonb
 then raise exception 'Cross-provider duplicate counted as new'; end if;
 select job_id into strict target from public.job_origins where source='gmail' and external_id='alert-1';
 if not exists(select from public.discovery where id=target and jsonb_array_length(sources)=4
  and decision='Eligible' and current_data->>'external_id'<>'alert-1') then raise exception 'Lost stronger evidence';end if;
 if public.record_alerts(jsonb_build_array(alert)) <> '{"origins":0,"added":0}'::jsonb
 then raise exception 'Gmail replay'; end if;
 if public.record_alerts(jsonb_build_array(alert||'{"canonical":"https://www.linkedin.com/jobs/view/123457","external_id":"alert-2"}')) <> '{"origins":1,"added":1}'::jsonb
 then raise exception 'Different job IDs collapsed'; end if;
 if public.vacancy_links('{"url":"https://ng.indeed.com/viewjob?src=job&jk=abc123"}')<>array['indeed/abc123']
 or public.vacancy_links('{"url":"https://evil.example.org/jobs/view/123456"}')<>'{}'::text[]
 then raise exception 'Unsafe or missing job key';end if;
end $$;
select set_config('request.jwt.claim.sub',gen_random_uuid()::text,true);
do $$ begin
 if exists(select from public.discovery_health) or exists(select from public.source_yield) or exists(select from public.discovery) or exists(select from public.job_versions) or exists(select from public.source_health)
 then raise exception 'Owner isolation'; end if;
 if exists(select from public.vacancy_checks) or exists(select from public.discovery_review)
 then raise exception 'Check visibility';end if;
 begin
 insert into public.source_runs(source,outcome) values('test','running');
 raise exception 'Unexpected insert';
 exception when insufficient_privilege then null;end;
end $$;
rollback;
