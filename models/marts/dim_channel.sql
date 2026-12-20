with channels as (
    select distinct coalesce(channel_name, 'Inconnu') as channel_name_fr
    from {{ ref('stg_311_requests') }}
)

select
    row_number() over (order by channel_name_fr) as channel_key,
    channel_name_fr,
    case channel_name_fr
        when 'Téléphone'      then 'Phone'
        when 'Personne'       then 'In person'
        when 'Mobile'         then 'Mobile app'
        when 'Courriel'       then 'Email'
        when 'Internet'       then 'Website'
        when 'Courrier'       then 'Mail'
        when 'Instance'       then 'Council or committee'
        when 'Médias sociaux' then 'Social media'
        when 'Télécopieur'    then 'Fax'
        when 'Inconnu'        then 'Unknown'
        else channel_name_fr
    end as channel_name
from channels