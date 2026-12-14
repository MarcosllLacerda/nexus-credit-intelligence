with counts as (
  select id, count(*) as rows, count(distinct month) as months
  from {{ ref('fact_monthly_credit_behavior') }} group by id
)
select s.id
from {{ ref('fact_credit_snapshot') }} s
left join counts c using(id)
left join {{ ref('fact_monthly_credit_behavior') }} m on m.id = s.id and m.month = s.month
where c.rows is distinct from 6 or c.months is distinct from 6
   or m.bill is distinct from s.latest_bill or m.payment is distinct from s.latest_payment
