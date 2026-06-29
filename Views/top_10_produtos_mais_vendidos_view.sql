CREATE VIEW top_10_produtos_mais_vendidos_view AS
SELECT
	prod.product_name,
	ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS total_vendas
FROM order_details as od
JOIN products AS prod ON prod.product_id = od.product_id
GROUP by prod.product_id
ORDER BY total_vendas DESC
LIMIT 10;