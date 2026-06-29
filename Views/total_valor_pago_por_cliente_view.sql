CREATE VIEW total_valor_pago_por_cliente_view AS
WITH PagoPorCliente AS (
    SELECT
        os.customer_id,
        ROUND(SUM((o.unit_price * o.quantity) * (1 - o.discount))::numeric, 2) AS total_price
    FROM order_details AS o
    JOIN orders AS os ON o.order_id = os.order_id
    GROUP BY os.customer_id
)
SELECT
	contact_name,
	total_price
FROM PagoPorCliente AS pc
JOIN customers AS c ON pc.customer_id = c.customer_id
ORDER BY total_price DESC;