-- One row per service request, complaint or comment (information requests are
-- counted separately in fct_information_requests_daily).

with requests as (

    select *
    from {{ ref('stg_311_requests') }}
    where request_nature <> 'Information'

)

select
    r.request_id,
    cast(strftime(r.created_at, '%Y%m%d') as integer)  as date_key,
    b.borough_key,
    a.activity_key,
    c.channel_key,
    s.status_key,
    r.request_nature,
    r.responsible_unit,
    r.created_at,
    r.last_status_at,
    r.latitude,
    r.longitude,
    s.status_group = 'Completed'                       as is_completed,
    case
        when s.status_group = 'Completed'
         and r.last_status_at >= r.created_at
        then date_diff('second', r.created_at, r.last_status_at) / 3600.0
    end                                                as resolution_hours
from requests r
left join {{ ref('dim_borough') }}  b on b.borough_name    = r.borough_name
left join {{ ref('dim_activity') }} a on a.activity_name_fr = r.activity_name
left join {{ ref('dim_channel') }}  c on c.channel_name_fr  = coalesce(r.channel_name, 'Inconnu')
left join {{ ref('dim_status') }}   s on s.status_name_fr   = r.last_status