CREATE VIEW clientes_reino_unido_mais_1000_view AS
SELECT
	company_name,
	ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS total_price
FROM customers  AS c
JOIN orders AS o ON o.customer_id = c.customer_id
JOIN order_details AS od ON od.order_id = o.order_id
WHERE LOWER(c.country) = 'uk'
GROUP BY c.customer_id
HAVING SUM((od.unit_price * od.quantity) * (1 - od.discount)) > 1000;