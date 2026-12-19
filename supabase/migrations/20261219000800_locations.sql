-- Preserve original observations and reclassify previously uncertain region conflicts.
with revised as (
 update public.job_origins set data=jsonb_set(data,'{rule}','"Incompatible location"')
 where data->>'rule' in ('Eligible','Verify restrictions','Verify location')
 and data->>'location' ~* '\y(americas|amer|latam|apac|asia|mexico|china|london|nairobi|san francisco|serbia|brazil|taiwan|japan|poland|argentina|spain|italy|south america|north america)\y'
 and data->>'location' !~* '\y(nigeria|lagos|abuja|worldwide|global|africa|emea)\y'
 returning owner_id,source,external_id,data
)
insert into public.job_versions(owner_id,source,external_id,data)
select * from revised;
