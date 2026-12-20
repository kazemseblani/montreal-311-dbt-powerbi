{{ config(severity='warn') }}

select request_id, created_at, last_status_at
from {{ ref('fct_service_requests') }}
where is_completed and resolution_hours is null