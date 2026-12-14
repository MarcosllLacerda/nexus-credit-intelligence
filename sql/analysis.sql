-- A. Monthly reconciliation. LAG and LEAD are computed per customer before aggregation.
with customer_changes as (
    select month, id, bill, payment,
           bill - lag(bill) over (partition by id order by month) as bill_delta,
           lead(payment) over (partition by id order by month) as next_payment
    from fact_monthly_credit_behavior
)
select month, count(*) as customers, sum(bill) as total_bill,
       sum(payment) as total_payment, median(bill_delta) as median_bill_delta,
       median(next_payment) as median_next_payment
from customer_changes group by month order by month;

-- B. Portfolio percentiles. September limits appear only once per customer.
select quantile_cont(limit_bal, [0.10, 0.50, 0.90]) as credit_limit_quantiles,
       quantile_cont(util_latest, [0.10, 0.50, 0.90]) as utilization_quantiles,
       sum(limit_bal) as limit_reconciliation
from fact_credit_snapshot;

-- C. Risk-segment concentration. The denominator is the validation cohort.
with balance as (select sum(exposure) as portfolio_limit from mart_risk_segments)
select band, clients, observed, pd, exposure / nullif(portfolio_limit, 0) as share_of_limit,
       rank() over (order by exposure desc) as concentration_rank
from mart_risk_segments cross join balance order by concentration_rank;

-- D. Consecutive observations with documented positive delay codes.
with observed as (
    select id, month, delayed,
           lag(delayed, 1, false) over (partition by id order by month) as previously_delayed
    from fact_monthly_credit_behavior
), latest as (
    select *, row_number() over (partition by id order by month desc) as row_within_customer
    from observed
)
select count(*) filter (where delayed and previously_delayed) as consecutive_latest,
       count(*) as customers
from latest where row_within_customer = 1;

-- E. Reconcile source target with the one-row fact via a dimension join.
select count(distinct c.id) as customers,
       sum(s.default_next_month) as events,
       (select count(*) from fact_monthly_credit_behavior) as monthly_rows
from dim_customer c join fact_credit_snapshot s using (id);

-- F. Most common special values in columns of the accepted source.
select field, negative, zero, missing
from mart_data_quality where negative > 0 or zero > 0 or missing > 0
order by negative desc, field;
