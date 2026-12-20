select
    row_number() over (order by status_name_fr) as status_key,
    status_name_fr,
    status_name_en,
    status_group
from {{ ref('status_labels') }}