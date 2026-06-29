CREATE VIEW total_receitas_1997_view AS
SELECT
	ROUND(SUM((o.unit_price * o.quantity) * (1 - o.discount))::numeric,2) as Total_price
FROM order_details AS o
JOIN (SELECT *
		FROM orders
		WHERE EXTRACT(YEAR FROM order_date) = 1997
		) AS os ON o.order_id = os.order_id;