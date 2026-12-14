select c.id, '2005-09' as month, c.limit_bal, c.default_next_month,
       c.bill_amt1 as latest_bill, c.pay_amt1 as latest_payment,
       f.util_latest, f.late_months
from {{ ref('stg_clients') }} c
join read_parquet('{{ env_var("NEXUS_RUNTIME") }}/silver/features.parquet') f using (id)
