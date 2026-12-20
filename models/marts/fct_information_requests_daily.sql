-- Information requests have no ID, status or location, so they are
-- aggregated by day, activity and channel.

select
    cast(strftime(r.created_at, '%Y%m%d') as integer)  as date_key,
    a.activity_key,
    c.channel_key,
    count(*)                                           as information_requests
from {{ ref('stg_311_requests') }} r
left join {{ ref('dim_activity') }} a on a.activity_name_fr = r.activity_name
left join {{ ref('dim_channel') }}  c on c.channel_name_fr  = coalesce(r.channel_name, 'Inconnu')
where r.request_nature = 'Information'
group by all