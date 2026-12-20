with activities as (
    select distinct activity_name
    from {{ ref('stg_311_requests') }}
    where activity_name is not null
)

select
    row_number() over (order by a.activity_name)      as activity_key,
    a.activity_name                                   as activity_name_fr,
    coalesce(c.activity_label_en, a.activity_name)    as activity_label,
    coalesce(c.category, 'Other')                     as category
from activities a
left join {{ ref('activity_categories') }} c
    on c.activity_name = a.activity_name