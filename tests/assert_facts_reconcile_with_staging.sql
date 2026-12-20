with counts as (
    select
        (select count(*) from {{ ref('stg_311_requests') }}) as staging_rows,
        (select count(*) from {{ ref('fct_service_requests') }})
          + (select sum(information_requests)
             from {{ ref('fct_information_requests_daily') }}) as fact_rows
)

select * from counts where staging_rows <> fact_rows