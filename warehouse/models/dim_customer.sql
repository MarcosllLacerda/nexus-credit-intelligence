select id, sex, education, marriage, age from {{ ref('stg_clients') }}
