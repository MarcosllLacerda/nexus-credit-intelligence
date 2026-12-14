-- The raw-column mapping is an independent oracle for the Python unpivot.
with expected as (
  select c.id, v.month, v.status, v.bill, v.payment, c.limit_bal
  from {{ ref('stg_clients') }} c,
  lateral (values
    ('2005-04', c.pay_6, c.bill_amt6, c.pay_amt6),
    ('2005-05', c.pay_5, c.bill_amt5, c.pay_amt5),
    ('2005-06', c.pay_4, c.bill_amt4, c.pay_amt4),
    ('2005-07', c.pay_3, c.bill_amt3, c.pay_amt3),
    ('2005-08', c.pay_2, c.bill_amt2, c.pay_amt2),
    ('2005-09', c.pay_0, c.bill_amt1, c.pay_amt1)
  ) v(month, status, bill, payment)
),
counts as (
  select id, month, count(*) as rows
  from {{ ref('fact_monthly_credit_behavior') }} group by id, month
),
differences as (
  select coalesce(e.id, m.id) as id, coalesce(e.month, m.month) as month
  from expected e
  full join {{ ref('fact_monthly_credit_behavior') }} m using (id, month)
  where e.id is null or m.id is null
     or e.status is distinct from m.status
     or e.bill is distinct from m.bill or e.payment is distinct from m.payment
     or (e.status > 0) is distinct from m.delayed
     or (case when e.limit_bal > 0 then e.bill / e.limit_bal end) is distinct from m.utilization
)
select id, month from differences
union all
select id, month from counts where rows <> 1
