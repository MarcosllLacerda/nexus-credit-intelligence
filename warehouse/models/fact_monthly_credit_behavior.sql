select m.*, (m.status > 0) as delayed, case when c.limit_bal > 0 then m.bill / c.limit_bal end as utilization
from read_parquet('{{ env_var("NEXUS_RUNTIME") }}/silver/monthly.parquet') m
join {{ ref('stg_clients') }} c using (id)
