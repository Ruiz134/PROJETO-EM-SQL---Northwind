# PROJETO EM SQL - Northwind

##### Créditos: <span style="color:cyan">**Luciano Vasconcelos**</span> (Meu professor na escola - Jornada de Dados)<br> **GitHub:** [lvgalvao](https://github.com/lvgalvao/Northwind-SQL-Analytics/tree/main) <br> **Link da Escola:** [Jornada de Dados](https://suajornadadedados.com.br/)


## Objetivo

Este repositório tem como objetivo apresentar um projeto realizado ao longo do curso de SQL, onde o professor <span style="color:cyan">**Luciano Vasconcelos**</span> passou um desafio para construir relatórios em SQL respondendo perguntas específicas para o banco de dados Northwind. 

`Atenção:`
```
As análises disponibilizadas aqui podem ser aplicadas em empresas de todos os tamanhos que desejam se tornar mais analíticas. Através destes relatórios, organizações poderão extrair insights valiosos de seus dados, ajudando na tomada de decisões estratégicas.
```

`Perguntas a serem respondidas:`

```
Relatórios de Receita
1- Qual foi o total de receitas no ano de 1997?
2- Faça uma análise de crescimento mensal e o cálculo de YTD

Segmentação de clientes
	3- Qual é o valor total que cada cliente já pagou até agora?
4- Separe os clientes em 5 grupos de acordo com o valor pago por cliente
5- Agora somente os clientes que estão nos grupos 3, 4 e 5 para que seja feita uma análise de Marketing especial com eles
6- Quais clientes do Reino Unido pagaram mais de 1000 dólares?

Top 10 Produtos Mais Vendidos
7- Identificar os 10 produtos mais vendidos.
```

## Contexto

O banco de dados `Northwind` contém os dados de vendas de uma empresa  chamada `Northwind Traders`, que importa e exporta alimentos especiais de todo o mundo. 

O banco de dados Northwind é ERP com dados de clientes, pedidos, inventário, compras, fornecedores, remessas, funcionários e contabilidade.

O conjunto de dados Northwind inclui dados de amostra para o seguinte:

* **Fornecedores:** Fornecedores e vendedores da Northwind
* **Clientes:** Clientes que compram produtos da Northwind
* **Funcionários:** Detalhes dos funcionários da Northwind Traders
* **Produtos:** Informações do produto
* **Transportadoras:** Os detalhes dos transportadores que enviam os produtos dos comerciantes para os clientes finais
* **Pedidos e Detalhes do Pedido:** Transações de pedidos de vendas ocorrendo entre os clientes e a empresa

<br>
<br>

# Respostas - Códigos SQL

1- Qual foi o total de receitas no ano de 1997?

```sql
SELECT
	ROUND(SUM((o.unit_price * o.quantity) * (1 - o.discount))::numeric,2) as Total_price
FROM order_details AS o
JOIN (SELECT *
		FROM orders
		WHERE EXTRACT(YEAR FROM order_date) = 1997
		) AS os ON o.order_id = os.order_id
```

<br>

2- Faça uma análise de crescimento mensal e o cálculo de YTD

```sql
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