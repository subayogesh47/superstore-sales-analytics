-- Superstore analytics queries (SQLite). Each block starts with "-- name: <file_name>".
-- name: q01_kpis
SELECT ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(SUM(profit)*100.0/SUM(sales),2) AS margin_pct,
       COUNT(DISTINCT order_id) AS orders, COUNT(DISTINCT customer_id) AS customers
FROM orders;
-- name: q02_monthly_revenue_mom
WITH m AS (SELECT year_month, SUM(sales) AS sales, SUM(profit) AS profit FROM orders GROUP BY year_month)
SELECT year_month, ROUND(sales,0) AS sales, ROUND(profit,0) AS profit,
       ROUND((sales - LAG(sales) OVER (ORDER BY year_month))*100.0/LAG(sales) OVER (ORDER BY year_month),1) AS mom_growth_pct,
       ROUND(SUM(sales) OVER (ORDER BY year_month),0) AS running_sales
FROM m ORDER BY year_month;
-- name: q03_yearly_yoy_by_region
WITH y AS (SELECT region, year, SUM(sales) AS sales, SUM(profit) AS profit FROM orders GROUP BY region, year)
SELECT region, year, ROUND(sales,0) AS sales, ROUND(profit,0) AS profit,
       ROUND(profit*100.0/sales,1) AS margin_pct,
       ROUND((sales - LAG(sales) OVER (PARTITION BY region ORDER BY year))*100.0/LAG(sales) OVER (PARTITION BY region ORDER BY year),1) AS yoy_sales_pct
FROM y ORDER BY region, year;
-- name: q04_top10_products_by_profit
SELECT product_name, category, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       RANK() OVER (ORDER BY SUM(profit) DESC) AS profit_rank
FROM orders GROUP BY product_name, category ORDER BY profit DESC LIMIT 10;
-- name: q05_bottom10_loss_making_products
SELECT product_name, category, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit, ROUND(AVG(discount)*100,1) AS avg_discount_pct
FROM orders GROUP BY product_name, category HAVING SUM(profit) < 0 ORDER BY profit ASC LIMIT 10;
-- name: q06_subcategory_rank_within_category
SELECT category, sub_category, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(SUM(profit)*100.0/SUM(sales),1) AS margin_pct,
       DENSE_RANK() OVER (PARTITION BY category ORDER BY SUM(profit) DESC) AS rank_in_category
FROM orders GROUP BY category, sub_category ORDER BY category, rank_in_category;
-- name: q07_discount_impact
SELECT discount_band, COUNT(*) AS order_lines, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(SUM(profit)*100.0/SUM(sales),1) AS margin_pct,
       ROUND(100.0*SUM(CASE WHEN profit<0 THEN 1 ELSE 0 END)/COUNT(*),1) AS pct_lines_losing_money
FROM orders GROUP BY discount_band
ORDER BY CASE discount_band WHEN 'No discount' THEN 1 WHEN 'Low (0-20%)' THEN 2 WHEN 'Medium (20-40%)' THEN 3 ELSE 4 END;
-- name: q08_region_category_profit_matrix
SELECT region, category, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(AVG(discount)*100,1) AS avg_discount_pct
FROM orders GROUP BY region, category ORDER BY region, profit DESC;
-- name: q09_worst_states
SELECT state, region, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit, ROUND(AVG(discount)*100,1) AS avg_discount_pct
FROM orders GROUP BY state, region HAVING SUM(profit) < 0 ORDER BY profit LIMIT 10;
-- name: q10_customer_value_quartiles
WITH c AS (SELECT customer_id, customer_name, SUM(sales) AS sales, SUM(profit) AS profit, COUNT(DISTINCT order_id) AS orders FROM orders GROUP BY 1,2),
     t AS (SELECT *, NTILE(4) OVER (ORDER BY sales DESC) AS spend_quartile FROM c)
SELECT spend_quartile, COUNT(*) AS customers, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(AVG(orders),1) AS avg_orders FROM t GROUP BY spend_quartile ORDER BY spend_quartile;
-- name: q11_shipping_performance
SELECT ship_mode, COUNT(DISTINCT order_id) AS orders, ROUND(AVG(ship_days),2) AS avg_ship_days, ROUND(SUM(profit)*100.0/SUM(sales),1) AS margin_pct
FROM orders GROUP BY ship_mode ORDER BY avg_ship_days;
