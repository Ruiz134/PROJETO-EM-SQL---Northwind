-- ============================================================
-- 1. Role avaliador — permissões restritas (sem DROP/ALTER em tabelas base)
-- ============================================================

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'avaliador') THEN
        CREATE ROLE avaliador WITH LOGIN PASSWORD 'avaliador123'
            NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE northwind TO avaliador;
GRANT USAGE  ON SCHEMA public TO avaliador;
GRANT CREATE ON SCHEMA public TO avaliador;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO avaliador;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO avaliador;

-- ============================================================
-- 2. Remove views criadas pelo northwind.sql (serão recriadas como avaliador)
-- ============================================================

DROP VIEW IF EXISTS total_receitas_1997_view          CASCADE;
DROP VIEW IF EXISTS analise_crescimento_mensal_view   CASCADE;
DROP VIEW IF EXISTS total_valor_pago_por_cliente_view CASCADE;
DROP VIEW IF EXISTS clientes_div_5_grupos_view        CASCADE;
DROP VIEW IF EXISTS clientes_grupos_3_4_5_view        CASCADE;
DROP VIEW IF EXISTS clientes_reino_unido_mais_1000_view CASCADE;
DROP VIEW IF EXISTS top_10_produtos_mais_vendidos_view CASCADE;

-- ============================================================
-- 3. Views criadas como avaliador (ownership necessário para CREATE OR REPLACE)
-- ============================================================

SET SESSION AUTHORIZATION avaliador;

-- ── Q1: Qual foi o total de receitas no ano de 1997?────────

CREATE VIEW total_receitas_1997_view AS
SELECT
	ROUND(SUM((o.unit_price * o.quantity) * (1 - o.discount))::numeric,2) as Total_price
FROM order_details AS o
JOIN (SELECT *
		FROM orders
		WHERE EXTRACT(YEAR FROM order_date) = 1997
		) AS os ON o.order_id = os.order_id;

-- ── Q2: Faça uma análise de crescimento mensal e o cálculo de YTD────────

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

-- ── Q3: Qual é o valor total que cada cliente já pagou até agora?────────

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


-- ── Q4: Separe os clientes em 5 grupos de acordo com o valor pago por cliente────────

CREATE VIEW clientes_div_5_grupos_view AS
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
ORDER BY total_price DESC;

-- ── Q5: Agora somente os clientes que estão nos grupos 3, 4 e 5 para que seja feita uma análise de Marketing especial com eles────────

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


-- ── Q6: Quais clientes do Reino Unido pagaram mais de 1000 dólares?────────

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


-- ── Q7: Identificar os 10 produtos mais vendidos.────────

CREATE VIEW top_10_produtos_mais_vendidos_view AS
SELECT
	prod.product_name,
	ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS total_vendas
FROM order_details as od
JOIN products AS prod ON prod.product_id = od.product_id
GROUP by prod.product_id
ORDER BY total_vendas DESC
LIMIT 10;

RESET SESSION AUTHORIZATION;