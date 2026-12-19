-- Re-evaluate cached statements without changing observation times or historical snapshots.
with revised as (
 update public.job_origins set data=jsonb_set(data,'{rule}','"Verify restrictions"')
 where data->>'rule'='Eligible' and (data->>'description') ~*
 'remote\s*[-:]\s*(usa?\y|uk\y|canada|europe)|eligible hiring locations|based in|us zone|country restrictions|applicants from|located in'
 returning owner_id,source,external_id,data
)
insert into public.job_versions(owner_id,source,external_id,data)
select * from revised;
