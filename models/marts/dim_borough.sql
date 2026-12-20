with boroughs as (
    select distinct borough_name
    from {{ ref('stg_311_requests') }}
    where borough_name is not null
)

select
    row_number() over (order by b.borough_name) as borough_key,
    b.borough_name,
    coalesce(t.borough_type, 'Unknown')         as borough_type
from boroughs b
left join {{ ref('borough_types') }} t
    on t.borough_name = b.borough_name