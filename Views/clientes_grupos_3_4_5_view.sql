CREATE VIEW clientes_grupos_3_4_5_view AS
WITH PagoPorCliente AS (
    SELECT
        os.customer_id,
        ROUND(SUM((o.unit_price * o.quantity) * (1 - o.discount))::numeric, 2) AS total_price
    FROM order_details AS o
    JOIN orders AS os ON o.order_id = os.order_id
    GROUP BY os.customer_id
), 
ClientesComGrupo AS (
	SELECT
		company_name,
		total_price,
		NTILE(5) OVER (ORDER BY total_price DESC) AS grupo
	FROM PagoPorCliente AS pc
	JOIN customers AS c ON pc.customer_id = c.customer_id
	ORDER BY total_price DESC
)
	SELECT
	    company_name,
	    total_price,
	    grupo
	FROM ClientesComGrupo
	WHERE grupo IN (3, 4, 5)
	ORDER BY total_price DESC;