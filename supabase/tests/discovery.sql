begin;
select set_config('request.jwt.claim.sub',(select owner_id::text from public.app_owner),true);
set local role authenticated;
do $$
declare a jsonb:=jsonb_build_object('external_id','fixture-a','identity','fixture-Lagos','canonical','https://example.org/job','rule','Eligible','closed',false,'early',now()-interval '168 hours','late',now()-interval '168 hours');
 b jsonb; target uuid;
begin
 perform public.record_listings('test-a',jsonb_build_array(a,a));
 select job_id into strict target from public.job_origins where source='test-a';
 if (select count(*) from public.job_versions where source='test-a')<>1 or
 not exists(select from public.discovery where id=target and decision='Eligible' and today)
 then raise exception 'Replay or boundary'; end if;
 b:=a||jsonb_build_object('external_id','fixture-b','early',now(),'late',now());
 perform public.record_listings('test-b',jsonb_build_array(b));
 if not exists(select from public.discovery where id=target and decision='Verify date' and jsonb_array_length(sources)=2 and earliest=now()-interval '168 hours')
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
select set_config('request.jwt.claim.sub',gen_random_uuid()::text,true);
do $$ begin
 if exists(select from public.discovery_health) or exists(select from public.source_yield) or exists(select from public.discovery) or exists(select from public.job_versions) or exists(select from public.source_health)
 then raise exception 'Owner isolation'; end if;
 begin
 insert into public.source_runs(source,outcome) values('test','running');
 raise exception 'Unexpected insert';
 exception when insufficient_privilege then null;end;
end $$;
rollback;
