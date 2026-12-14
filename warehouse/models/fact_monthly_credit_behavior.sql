select m.*, (m.status > 0) as delayed, m.bill / nullif(c.limit_bal, 0) as utilization
from read_parquet('{{ env_var("NEXUS_RUNTIME") }}/silver/monthly.parquet') m
join {{ ref('stg_clients') }} c using (id)
