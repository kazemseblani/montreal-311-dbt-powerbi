-- One row per 311 contact. Types are cast here; address-level columns are dropped.

with source as (

    select * from {{ source('raw', 'requetes311') }}

),

renamed as (

    select
        nullif(ID_UNIQUE, '')                       as request_id,
        NATURE                                      as request_nature_fr,
        case NATURE
            when 'Requete'     then 'Request'
            when 'Information' then 'Information'
            when 'Commentaire' then 'Comment'
            when 'Plainte'     then 'Complaint'
        end                                         as request_nature,
        ACTI_NOM                                    as activity_name,
        ARRONDISSEMENT                              as borough_name,
        UNITE_RESP_PARENT                           as responsible_unit,
        PROVENANCE_ORIGINALE                        as channel_name,
        try_cast(DDS_DATE_CREATION as timestamp)    as created_at,
        DERNIER_STATUT                              as last_status,
        try_cast(DATE_DERNIER_STATUT as timestamp)  as last_status_at,
        try_cast(LOC_LAT as double)                 as latitude,
        try_cast(LOC_LONG as double)                as longitude
    from source

)

select * from renamed