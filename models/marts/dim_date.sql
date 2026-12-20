with bounds as (
    select min(cast(created_at as date)) as first_date,
           max(cast(created_at as date)) as last_date
    from {{ ref('stg_311_requests') }}
),

days as (
    select cast(unnest(generate_series(first_date, last_date, interval 1 day)) as date) as full_date
    from bounds
)

select
    cast(strftime(full_date, '%Y%m%d') as integer)           as date_key,
    full_date,
    year(full_date)                                          as calendar_year,
    quarter(full_date)                                       as calendar_quarter,
    month(full_date)                                         as calendar_month,
    strftime(full_date, '%B')                                as month_name,
    isodow(full_date)                                        as iso_day_of_week,
    strftime(full_date, '%A')                                as day_name,
    isodow(full_date) >= 6                                   as is_weekend,
    last_day(full_date) <= (select last_date from bounds)    as is_complete_month
from days