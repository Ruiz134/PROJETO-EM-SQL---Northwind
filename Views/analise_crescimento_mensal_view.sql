CREATE VIEW analise_crescimento_mensal_view AS
WITH ReceitasMensais AS (
    SELECT
        EXTRACT(YEAR FROM o.order_date) AS ano,
        EXTRACT(MONTH FROM o.order_date) AS mes,
        ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS receita_mensal
    FROM orders o
    JOIN order_details od ON od.order_id = o.order_id
    GROUP BY 1, 2
	),
	ReceitasMensaisYTD AS (
    SELECT
        ano, 
        mes, 
        receita_mensal,
		SUM(receita_mensal) OVER (PARTITION BY ano ORDER BY mes ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS receita_ytd,
		LAG(receita_mensal) OVER (PARTITION BY ano ORDER BY mes) AS receita_mes_anterior
	FROM
		ReceitasMensais
	)
	SELECT
		ano,
		mes,
		receita_mensal,
		receita_mensal - receita_mes_anterior AS diferenca_mes,
		receita_ytd,
		ROUND((receita_mensal - receita_mes_anterior) / receita_mes_anterior * 100, 2) AS "%cresc_mensal"
	FROM 
		ReceitasMensaisYTD 
	ORDER BY 
		ano, mes;