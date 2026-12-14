select strftime(month, '%Y-%m') as month,
       date_part('month', month)::integer as month_number
from generate_series(date '2005-04-01', date '2005-09-01', interval 1 month) t(month)
