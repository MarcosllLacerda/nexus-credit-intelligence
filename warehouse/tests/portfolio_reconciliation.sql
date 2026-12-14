with expected as (
  select count(*) as clients, sum(limit_bal) as total_limit, avg(default_next_month) as observed_rate,
         sum(bill_amt1) as latest_bills, sum(pay_amt1) as latest_payments
  from {{ ref('stg_clients') }}
),
snapshot as (
  select count(*) as clients, sum(limit_bal) as total_limit, avg(default_next_month) as observed_rate,
         sum(latest_bill) as latest_bills, sum(latest_payment) as latest_payments
  from {{ ref('fact_credit_snapshot') }}
),
expected_months as (
  select month, count(*) as clients, sum(bill) as bills, sum(payment) as payments,
         avg(delayed::int) as delay_rate
  from {{ ref('fact_monthly_credit_behavior') }} group by month
)
select 'snapshot' as check_name
where exists (select * from expected except all select * from snapshot)
union all
select 'snapshot row'
where exists (
  select 1 from {{ ref('stg_clients') }} c
  full join {{ ref('fact_credit_snapshot') }} s using (id)
  where c.id is null or s.id is null or s.month is distinct from '2005-09'
     or c.limit_bal is distinct from s.limit_bal
     or c.default_next_month is distinct from s.default_next_month
     or c.bill_amt1 is distinct from s.latest_bill
     or c.pay_amt1 is distinct from s.latest_payment
)
union all
select 'portfolio'
where exists (
  select * from expected except all
  select clients, total_limit, observed_rate, latest_bills, latest_payments
  from {{ ref('mart_credit_portfolio') }}
) or (select count(*) from {{ ref('mart_credit_portfolio') }}) <> 1
union all
select 'monthly mart'
where exists (
  (select * from expected_months except all
   select month, clients, bills, payments, delay_rate from {{ ref('mart_monthly_behavior') }})
  union all
  (select month, clients, bills, payments, delay_rate from {{ ref('mart_monthly_behavior') }}
   except all select * from expected_months)
)
