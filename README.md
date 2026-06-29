 
 
 # 🐘 PROJETO EM SQL  - Northwind ⛁

⟶ **Créditos:** <span style="color:cyan">**Luciano Vasconcelos**</span> (Meu professor na escola - Jornada de Dados) <br>
⟶ **GitHub:** [lvgalvao](https://github.com/lvgalvao/Northwind-SQL-Analytics/tree/main) <br>
⟶ **Link da Escola:** [Jornada de Dados](https://suajornadadedados.com.br/) <br>

---
### 🎯 **Objetivo**

Este repositório tem como objetivo apresentar um projeto realizado ao longo do curso de SQL, onde o professor <span style="color:cyan">**Luciano Vasconcelos**</span> passou um desafio para construir relatórios em SQL respondendo perguntas específicas para o banco de dados Northwind. 

---

### 🚨 **Atenção**
```
As análises disponibilizadas aqui podem ser aplicadas em empresas de todos os tamanhos que desejam se tornar mais analíticas. Através destes relatórios, organizações poderão extrair insights valiosos de seus dados, ajudando na tomada de decisões estratégicas.
```

### ❓ **Perguntas a serem respondidas**
```
➤ Relatórios de Receita
1- Qual foi o total de receitas no ano de 1997?
2- Faça uma análise de crescimento mensal e o cálculo de YTD

➤ Segmentação de clientes
3- Qual é o valor total que cada cliente já pagou até agora?
4- Separe os clientes em 5 grupos de acordo com o valor pago por cliente
5- Agora somente os clientes que estão nos grupos 3, 4 e 5 para que seja feita uma análise de Marketing especial com eles
6- Quais clientes do Reino Unido pagaram mais de 1000 dólares?

➤ Top 10 Produtos Mais Vendidos
7- Identificar os 10 produtos mais vendidos.
```

---

### 📚 **Contexto**

O banco de dados `Northwind` contém os dados de vendas de uma empresa  chamada `Northwind Traders`, que importa e exporta alimentos especiais de todo o mundo. 

O banco de dados Northwind é ERP com dados de clientes, pedidos, inventário, compras, fornecedores, remessas, funcionários e contabilidade.

O conjunto de dados Northwind inclui dados de amostra para o seguinte:

* **Fornecedores:** Fornecedores e vendedores da Northwind
* **Clientes:** Clientes que compram produtos da Northwind
* **Funcionários:** Detalhes dos funcionários da Northwind Traders
* **Produtos:** Informações do produto
* **Transportadoras:** Os detalhes dos transportadores que enviam os produtos dos comerciantes para os clientes finais
* **Pedidos e Detalhes do Pedido:** Transações de pedidos de vendas ocorrendo entre os clientes e a empresa

---

### 👀 **Visualização Manual:** 

Inserindo Query do arquivo na ferramenta SQL
<br>
Utilize o arquivo `nortwhind.sql`, para popular o seu banco de dados.
Na ferramenta SQL, cole o conteudo do arquivo e aperte o ▶️.


### ⚙️ **Visualização Interativa — Streamlit**

As Views SQL do projeto estão expostas em uma interface web via **Streamlit**, disponível em `http://localhost:8501` ao subir o Docker Compose.

#### 🛠️ **Pré-requisito — Instalar o Docker**

O projeto utiliza 🐋 **Docker** e 🐳 **Docker Compose**. Caso ainda não tenha instalado:

<details>
<summary><strong>🐧 Linux (Ubuntu / Debian)</strong></summary>

```bash
# Instala o Docker Engine + Docker Compose plugin
curl -fsSL https://get.docker.com | sh

# Adiciona seu usuário ao grupo docker (evita precisar de sudo)
sudo usermod -aG docker $USER

# Aplica o grupo sem precisar sair da sessão
newgrp docker
```

</details>

<details>
<summary><strong>🍎 macOS</strong></summary>

Baixe e instale o **Docker Desktop** diretamente do site oficial:
[https://www.docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop)

Após a instalação, o Docker Desktop já inclui o Docker Compose.

</details>

<details>
<summary><strong>🪟 Windows</strong></summary>

Baixe e instale o **Docker Desktop** com suporte a WSL 2:
[https://www.docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop)

> Certifique-se de habilitar a integração com WSL 2 durante a instalação.

</details>

<br>

🔎 Verifique se a instalação foi bem-sucedida:


```bash
docker --version
docker compose version
```
---

### 🤔 **Como iniciar**

```bash
# Primeira vez (ou após alterações): rebuild obrigatório
docker compose up --build

# Execuções seguintes
docker compose up
```

> 🚨 **Atenção:** se você já tinha o container `db` rodando anteriormente, execute
> `docker compose down -v && docker compose up --build` para reinicializar o
> banco com as novas views.

### ⚛️ **Funcionalidades da interface**

| Funcionalidade | Descrição |
|---|---|
| 📋 Seleção de view | Lista automática de todas as views do schema `public` |
| 📝 Editor SQL | Visualize e edite a definição SQL diretamente no browser |
| ▶️ Executar alteração | Aplica `CREATE OR REPLACE VIEW` com o SQL editado |
| 🔄 Restaurar original | Recarrega a definição original do banco (desfaz edição) |
| 📊 Preview de dados | Exibe o resultado da view com contagem de linhas e colunas |

---

## 🔒 Decisão de Segurança — Usuário Restrito

A aplicação Streamlit conecta ao banco utilizando o role **`avaliador`**, criado
com permissões intencionalmente limitadas:

| Permissão | Concedida? |
|---|---|
| `CONNECT` no banco | ✅ |
| `USAGE` no schema `public` | ✅ |
| `CREATE` no schema `public` (para criar/substituir views) | ✅ |
| `SELECT` em todas as tabelas | ✅ |
| `INSERT / UPDATE / DELETE` em tabelas | ❌ |
| `DROP TABLE` | ❌ |
| `CREATE TABLE / ALTER TABLE` | ❌ |
| Acesso a outros schemas | ❌ |

👉 **Por que edição livre de SQL é permitida?**
A interface permite que o avaliador edite e execute SQL arbitrário via
`CREATE OR REPLACE VIEW`. Isso é **intencional para fins didáticos e de
avaliação**: demonstra domínio de Window Functions, CTEs e otimização de
queries em tempo real. O risco é mitigado porque:

1. O ambiente roda **localmente em Docker**, isolado da rede.
2. O usuário `avaliador` **não pode destruir tabelas ou dados** — apenas criar
   e substituir views no schema `public`.
3. Para resetar o ambiente ao estado original, basta executar:

   ```bash
   docker compose down -v && docker compose up --build
   ```

<br>
<br>

---

# ✍🏻 Respostas - Códigos SQL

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
```

<br>

3- Qual é o valor total que cada cliente já pagou até agora?

```sql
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
```

<br>

4- Separe os clientes em 5 grupos de acordo com o valor pago por cliente

```sql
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
```

<br>

5- Agora somente os clientes que estão nos grupos 3, 4 e 5

```sql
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
)
SELECT company_name, total_price, grupo
FROM ClientesComGrupo
WHERE grupo IN (3, 4, 5)
ORDER BY total_price DESC;
```

<br>

6- Quais clientes do Reino Unido pagaram mais de 1000 dólares?

```sql
SELECT
	company_name,
	ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS total_price
FROM customers  AS c
JOIN orders AS o ON o.customer_id = c.customer_id
JOIN order_details AS od ON od.order_id = o.order_id
WHERE LOWER(c.country) = 'uk'
GROUP BY c.customer_id
HAVING SUM((od.unit_price * od.quantity) * (1 - od.discount)) > 1000
```

<br>

7- Identificar os 10 produtos mais vendidos.

```sql
SELECT
	prod.product_name,
	ROUND(SUM((od.unit_price * od.quantity) * (1 - od.discount))::numeric, 2) AS total_vendas
FROM order_details as od
JOIN products AS prod ON prod.product_id = od.product_id
GROUP by prod.product_id
ORDER BY total_vendas DESC
LIMIT 10
```



Obrigado! ✌