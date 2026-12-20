{{ config(severity='warn') }}

select request_id, created_at, last_status_at
from {{ ref('stg_311_requests') }}
where last_status_at < created_at