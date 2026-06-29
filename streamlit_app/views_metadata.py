VIEW_META: dict[str, dict] = {
    "total_receitas_1997_view": {
        "question": "1- Qual foi o total de receitas no ano de 1997?",
        "title": "💰 Receita Total em 1997",
        "desc": (
            "Soma da receita líquida (descontos aplicados) de todos os pedidos fechados em 1997. \n"
            "Técnica: `JOIN` com subquery filtrada por ano."
        ),
        "tags": ["Agregação", "JOIN", "Subquery"],
        "sql": """\
SELECT
	ROUND(SUM((o.unit_price * o.quantity) * (1 - o.discount))::numeric,2) as Total_price
FROM order_details AS o
JOIN (SELECT *
		FROM orders
		WHERE EXTRACT(YEAR FROM order_date) = 1997
		) AS os ON o.order_id = os.order_id""",
    },
    "analise_crescimento_mensal_view": {
        "question": "2- Faça uma análise de crescimento mensal e o cálculo de YTD",
        "title": "📈 Crescimento Mensal & YTD",
        "desc": (
            "Receita mês a mês com variação absoluta, acumulado YTD e percentual "
            "de crescimento. Técnicas: **CTE** + **Window Functions** (`LAG`, `SUM OVER`)."
        ),
        "tags": ["CTE", "Window Function", "LAG", "SUM OVER", "YTD"],
        "sql": """\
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
		ano, mes;""",
    },
    "total_valor_pago_por_cliente_view": {
        "question": "3- Qual é o valor total que cada cliente já pagou até agora?",
        "title": "👥 Valor Pago por Cliente",
        "desc": (
            "Valor total pago por cada cliente, ordenado por ordem de clientes que mais pagaram. "
            "Técnicas: **JOIN** + **GROUP BY** + **ORDER BY**."
        ),
        "tags": ["JOIN", "GROUP BY", "ORDER BY", "ROUND"],
        "sql": """\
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
ORDER BY total_price DESC;""",
    },
    "clientes_div_5_grupos_view": {
        "question": "4- Separe os clientes em 5 grupos de acordo com o valor pago por cliente.",
        "title": "🍕 Segmentação de Clientes",
        "desc": (
            "Clientes divididos em 5 quintis pelo valor total pago. "
            "Técnicas: **CTE** + **NTILE**."
        ),
        "tags": ["CTE", "Window Function", "NTILE"],
        "sql": """\
WITH PagoPorCliente AS (
    SELECT
        os.customer_id,
        ROUND(SUM((o.unit_price * o.quantity) * (1 - o.discount))::numeric, 2) AS total_price
    FROM order_details AS o
    JOIN orders AS os ON o.order_id = os.order_id
    GROUP BY os.customer_id
)
SELECT
	company_name,
	total_price,
	NTILE(5) OVER (ORDER BY total_price DESC) AS grupo
FROM PagoPorCliente AS pc
JOIN customers AS c ON pc.customer_id = c.customer_id
ORDER BY total_price DESC;""",
    },
    "clientes_grupos_3_4_5_view": {
        "question": "5- Agora somente os clientes que estão nos grupos 3, 4 e 5 para que seja feita uma análise de Marketing especial com eles",
        "title": "Segmento específico de clientes (Grupos 3, 4 e 5)",
        "desc": (
            "Clientes divididos em 5 grupos pelo valor total pago. "
            "Técnicas: **CTE** + **NTILE** + **WHERE**."
        ),
        "tags": ["CTE", "NTILE", "WHERE"],
        "sql": """\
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
	ORDER BY total_price DESC;""",
    },

    "clientes_reino_unido_mais_1000_view": {
        "question": "6- Quais clientes do Reino Unido pagaram mais de 1000 dólares?",
        "title": "🇬🇧 Clientes do Reino Unido com gastos superiores a $1000",
        "desc": (
            "Clientes do Reino Unido com total de compras acima de USD 1.000. "
            "Técnicas: **GROUP BY**, **HAVING** + múltiplos **JOIN**s."
        ),
        "tags": ["GROUP BY", "HAVING", "Filtro por país"],
        "sql": """\
SELECT
	company_name,
	ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS total_price
FROM customers  AS c
JOIN orders AS o ON o.customer_id = c.customer_id
JOIN order_details AS od ON od.order_id = o.order_id
WHERE LOWER(c.country) = 'uk'
GROUP BY c.customer_id
HAVING SUM((od.unit_price * od.quantity) * (1 - od.discount)) > 1000
ORDER BY total_price DESC""",
    },
    "top_10_produtos_mais_vendidos_view": {
        "question": "7- Identificar os 10 produtos mais vendidos.",
        "title": "🏆 Top 10 Produtos por Receita",
        "desc": (
            "Os 10 produtos com maior receita líquida total, ordenados de forma "
            "decrescente. Técnicas: `GROUP BY`, `ORDER BY`, `LIMIT`."
        ),
        "tags": ["Ranking", "GROUP BY", "LIMIT"],
        "sql": """\
SELECT
	prod.product_name,
	ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS total_vendas
FROM order_details as od
JOIN products AS prod ON prod.product_id = od.product_id
GROUP by prod.product_id
ORDER BY total_vendas DESC
LIMIT 10""",
    },
}
