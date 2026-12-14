select month, count(*) as clients, sum(bill) as bills, sum(payment) as payments,
       avg(delayed::int) as delay_rate, avg(utilization) as mean_utilization
from {{ ref('fact_monthly_credit_behavior') }} group by month order by month
