# Sales Data Pipeline

Projeto de Engenharia de Dados que implementa um pipeline local de vendas utilizando Python, PostgreSQL, dbt e Docker.

## Objetivo

Construir um pipeline simples para praticar fundamentos de Engenharia de Dados, incluindo:

- ingestão de arquivos CSV;
- carga de dados em PostgreSQL;
- transformação com dbt;
- modelagem em camadas;
- testes de qualidade;
- consultas analíticas;
- execução local com Docker.

## Arquitetura

```text
CSV
 ↓
Python
 ↓
PostgreSQL
 ↓
dbt
 ↓
Tabelas analíticas
```

O fluxo de dados está organizado em três camadas principais:

```text
CSV → Raw → Staging → Mart
```

## Tecnologias utilizadas

- Python
- pandas
- psycopg2
- PostgreSQL
- dbt
- Docker
- SQL
- Git

## Estrutura do projeto

```text
sales-data-pipeline/
├── data/
│   ├── customers.csv
│   ├── products.csv
│   ├── orders.csv
│   └── order_items.csv
│
├── src/
│   ├── load_customers.py
│   ├── load_products.py
│   ├── load_orders.py
│   └── load_order_items.py
│
├── sql/
│   └── create_tables.sql
│
├── ecommerce_dbt/
│   └── models/
│       ├── staging/
│       │   ├── sources.yml
│       │   ├── schema.yml
│       │   ├── stg_customers.sql
│       │   ├── stg_products.sql
│       │   ├── stg_orders.sql
│       │   └── stg_order_items.sql
│       │
│       └── marts/
│           └── fact_sales.sql
│
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Dados de entrada

O projeto utiliza quatro arquivos CSV:

- `customers.csv`: dados dos clientes;
- `products.csv`: catálogo de produtos;
- `orders.csv`: pedidos realizados;
- `order_items.csv`: itens associados aos pedidos.

## Camada Raw

Os arquivos CSV são lidos utilizando Python e pandas.

Os dados são enviados ao PostgreSQL através do psycopg2 e armazenados nas seguintes tabelas:

- `raw_customers`
- `raw_products`
- `raw_orders`
- `raw_order_items`

Os scripts utilizam `ON CONFLICT DO NOTHING` para evitar a duplicação dos registros quando uma carga é executada novamente.

## Camada Staging

O dbt utiliza as tabelas raw como sources e cria os seguintes modelos de staging:

- `stg_customers`
- `stg_products`
- `stg_orders`
- `stg_order_items`

A camada staging é responsável pela limpeza e padronização inicial dos dados antes da construção dos modelos analíticos.

## Camada Mart

O principal modelo analítico do projeto é:

- `fact_sales`

Esse modelo combina dados de:

- pedidos;
- itens dos pedidos;
- produtos.

O valor de cada item vendido é calculado através de:

```text
total_value = quantity × price
```

A `fact_sales` possui informações como:

- pedido;
- data da venda;
- cliente;
- produto;
- quantidade;
- preço;
- valor total.

## Consultas analíticas

A partir da `fact_sales`, é possível responder perguntas de negócio como:

- Qual é a receita total?
- Qual é a receita por mês?
- Quais produtos venderam mais unidades?

### Receita total

Com os dados de exemplo utilizados no projeto:

```text
R$ 3.830,00
```

### Receita mensal

```text
Janeiro/2026   → R$ 1.510,00
Fevereiro/2026 → R$ 2.120,00
Março/2026     → R$   200,00
```

### Produtos mais vendidos

```text
Produto 2 → 4 unidades
Produto 3 → 3 unidades
Produto 1 → 2 unidades
Produto 5 → 1 unidade
Produto 4 → 1 unidade
```

## Testes de qualidade

Foram implementados testes de qualidade com dbt nos principais identificadores dos modelos staging.

Os testes utilizados são:

- `unique`
- `not_null`

Eles verificam se os identificadores não possuem valores duplicados ou nulos.

Para executar os testes:

```bash
dbt test
```

Atualmente o projeto possui 8 testes de dados.

## Como executar o projeto

### 1. Criar e ativar o ambiente virtual

No Windows:

```bash
python -m venv .venv
```

Ative o ambiente:

```bash
.venv\Scripts\activate
```

### 2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar as variáveis de ambiente

Crie um arquivo `.env` baseado no `.env.example`.

Exemplo:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=your_password
```

### 4. Subir o PostgreSQL

Com Docker Desktop em execução:

```bash
docker compose up -d
```

### 5. Criar as tabelas raw

Execute o arquivo:

```text
sql/create_tables.sql
```

no banco PostgreSQL.

### 6. Executar as cargas

Na raiz do projeto:

```bash
python src/load_customers.py
python src/load_products.py
python src/load_orders.py
python src/load_order_items.py
```

### 7. Executar as transformações dbt

Entre no projeto dbt:

```bash
cd ecommerce_dbt
```

Teste a conexão:

```bash
dbt debug
```

Execute os modelos:

```bash
dbt run
```

Execute os testes:

```bash
dbt test
```

## Fluxo completo

O pipeline implementado neste projeto segue o fluxo:

```text
customers.csv ────┐
products.csv ─────┤
orders.csv ───────┼──→ Python/pandas
order_items.csv ──┘
                        ↓
                   PostgreSQL
                        ↓
                    Raw tables
                        ↓
                       dbt
                        ↓
                 Staging models
                        ↓
                   fact_sales
                        ↓
               Análises de vendas
```

## Conceitos praticados

Este projeto foi desenvolvido para praticar conceitos fundamentais de Engenharia de Dados, incluindo:

- ingestão de dados;
- pipelines de dados;
- leitura de CSV com pandas;
- conexão entre Python e PostgreSQL;
- SQL;
- idempotência;
- prevenção de duplicações;
- Docker;
- dbt;
- sources e `source()`;
- dependências entre modelos com `ref()`;
- modelagem Raw → Staging → Mart;
- tabela fato;
- testes de qualidade;
- consultas analíticas;
- Git e versionamento de código.

## Resultado

Ao final, o projeto implementa um pipeline local completo:

```text
CSV
 ↓
Python
 ↓
PostgreSQL
 ↓
dbt
 ↓
Modelos analíticos
 ↓
Análises de vendas
```

O projeto demonstra, de forma prática, a integração entre Python, SQL, PostgreSQL, dbt e Docker na construção de um pipeline de Engenharia de Dados.