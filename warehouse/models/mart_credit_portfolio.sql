select count(*) as clients, sum(limit_bal) as total_limit, avg(limit_bal) as average_limit,
       median(limit_bal) as median_limit, avg(default_next_month) as observed_rate,
       avg(util_latest) as mean_utilization, sum(latest_bill) as latest_bills,
       sum(latest_payment) as latest_payments
from {{ ref('fact_credit_snapshot') }}
