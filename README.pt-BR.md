[English](README.md) | **Português (BR)**

# Integração e preparação de dados de vendas

Pipeline desenvolvido com Python, PostgreSQL, dbt e Docker para integrar e preparar dados de vendas para análise.

O processo reúne informações de clientes, produtos, pedidos e itens vendidos, originalmente distribuídas em arquivos CSV, em uma base estruturada para consultas e análises comerciais.

A solução inclui ingestão, tratamento, padronização e testes de qualidade dos dados, além da construção de uma tabela fato que permite analisar receita, volume de vendas e desempenho de produtos.

## Arquitetura

```text
CSV → Python/pandas → PostgreSQL Raw → dbt Staging → dbt Mart → Analytics
```

### Diagrama da arquitetura

![Arquitetura do Sales Data Pipeline](docs/sales-data-pipeline-architecture.png)

O fluxo está organizado em três camadas:

- **Raw:** dados carregados diretamente dos arquivos CSV;
- **Staging:** limpeza, seleção e padronização dos dados;
- **Mart:** construção da tabela analítica `fact_sales`.

## Tecnologias utilizadas

- Python
- pandas
- psycopg2
- PostgreSQL 16
- dbt
- Docker e Docker Compose
- SQL
- Git e GitHub

## Estrutura do projeto

```text
sales-data-pipeline/
├── data/
│   ├── customers.csv
│   ├── order_items.csv
│   ├── orders.csv
│   └── products.csv
├── docs/
│   ├── architecture.png
│   ├── dbt-lineage.png
│   └── fact-sales-result.png
├── ecommerce_dbt/
│   ├── models/
│   │   ├── marts/
│   │   │   └── fact_sales.sql
│   │   └── staging/
│   │       ├── schema.yml
│   │       ├── sources.yml
│   │       ├── stg_customers.sql
│   │       ├── stg_order_items.sql
│   │       ├── stg_orders.sql
│   │       └── stg_products.sql
│   └── dbt_project.yml
├── sql/
│   └── create_tables.sql
├── src/
│   ├── load_customers.py
│   ├── load_order_items.py
│   ├── load_orders.py
│   └── load_products.py
├── .env.example
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Dados de entrada

O pipeline utiliza quatro arquivos CSV:

| Arquivo | Conteúdo |
|---|---|
| `customers.csv` | Cadastro de clientes |
| `products.csv` | Catálogo, categorias e preços dos produtos |
| `orders.csv` | Pedidos e datas das vendas |
| `order_items.csv` | Produtos e quantidades de cada pedido |

## Funcionamento do pipeline

### 1. Ingestão

Os scripts Python leem os arquivos CSV com pandas e carregam os registros nas tabelas:

- `raw_customers`;
- `raw_products`;
- `raw_orders`;
- `raw_order_items`.

As inserções utilizam `ON CONFLICT DO NOTHING` para impedir a duplicação de identificadores quando uma carga é executada novamente.

### 2. Transformação

O dbt utiliza as tabelas raw como sources e cria os modelos:

- `stg_customers`;
- `stg_products`;
- `stg_orders`;
- `stg_order_items`.

Esses modelos formam a camada de staging utilizada pela camada analítica.

### 3. Modelagem analítica

O modelo `fact_sales` combina pedidos, itens e produtos. Cada linha representa um item vendido e contém:

- pedido e data da venda;
- cliente e produto;
- quantidade e preço;
- valor total do item.

O valor é calculado por:

```text
total_value = quantity × price
```

### Lineage dos modelos

O lineage gerado pelo dbt apresenta as dependências entre os modelos de staging e a tabela analítica `fact_sales`.

![Lineage dos modelos dbt](docs/dbt-lineage.png)

## Qualidade dos dados

O projeto utiliza testes do dbt nos principais identificadores da camada de staging:

- `unique` para detectar identificadores duplicados;
- `not_null` para detectar identificadores nulos.

Atualmente são executados oito testes de qualidade:

```bash
dbt test
```

## Como executar

### 1. Clone o repositório

```bash
git clone https://github.com/leomtsantos/sales-data-pipeline.git
cd sales-data-pipeline
```

### 2. Crie e ative o ambiente virtual

No PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure as variáveis de ambiente

Crie o arquivo `.env` a partir do `.env.example`:

```powershell
Copy-Item .env.example .env
```

Configuração local utilizada:

```env
DB_HOST=127.0.0.1
DB_PORT=5433
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=postgres
```

> A porta `5433` no host evita conflito com outra instalação local do PostgreSQL. Dentro do container, o PostgreSQL continua utilizando a porta `5432`.

### 4. Inicie o PostgreSQL

```powershell
docker compose up -d
docker compose ps
```

### 5. Crie as tabelas raw

```powershell
Get-Content .\sql\create_tables.sql | docker exec -i sales_postgres psql -U postgres -d ecommerce
```

### 6. Execute as cargas

```powershell
python .\src\load_customers.py
python .\src\load_products.py
python .\src\load_orders.py
python .\src\load_order_items.py
```

### 7. Configure o profile do dbt

Crie ou atualize o arquivo `%USERPROFILE%\.dbt\profiles.yml`:

```yaml
ecommerce_dbt:
  target: dev
  outputs:
    dev:
      type: postgres
      host: 127.0.0.1
      port: 5433
      user: postgres
      password: postgres
      dbname: ecommerce
      schema: public
      threads: 4
```

### 8. Execute as transformações e os testes

```powershell
Set-Location .\ecommerce_dbt
dbt debug
dbt run
dbt test
```

## Validação do pipeline

O projeto foi validado ponta a ponta, desde a ingestão dos arquivos CSV até a construção da tabela `fact_sales`.

Foram verificados:

- carregamento das quatro fontes no PostgreSQL;
- criação dos modelos de staging;
- construção da tabela analítica;
- aprovação dos oito testes do dbt;
- dependências entre os modelos por meio do lineage;
- repetição das cargas sem duplicar identificadores existentes;
- execução de consultas analíticas sobre os dados transformados.

## Resultado

Após a execução do pipeline, os dados ficam disponíveis na tabela `analytics.fact_sales`.

![Resultado da fact_sales no PostgreSQL](docs/fact-sales-result.png)

Exemplo de consulta:

```sql
SELECT
    order_id,
    order_date,
    customer_id,
    product_id,
    quantity,
    price,
    total_value
FROM analytics.fact_sales
ORDER BY order_date, order_id, product_id;
```

Com os dados de exemplo, o pipeline permite analisar:

- receita total;
- receita por período;
- produtos com maior volume de vendas;
- quantidade vendida por produto;
- composição dos pedidos.

## Limitações atuais

- execução manual dos scripts de ingestão;
- cargas adequadas a pequenos volumes de dados;
- ausência de testes automatizados para o código Python;
- cobertura de testes do dbt concentrada na camada de staging;
- ambiente preparado exclusivamente para desenvolvimento local.

## Próximos passos

- automatizar o fluxo completo de ingestão e transformação;
- adicionar testes de relacionamento e regras de negócio no dbt;
- criar testes automatizados para os scripts Python;
- implementar cargas em lote ou incrementais;
- configurar CI/CD com GitHub Actions;
- adicionar monitoramento e observabilidade;
- conectar a camada Mart a um dashboard.

## Resultado final

O projeto demonstra, de forma prática, a construção de um pipeline local com ingestão, armazenamento, transformação, testes de qualidade e disponibilização de dados para análise.

```text
CSV → Python → PostgreSQL → dbt → fact_sales → Analytics
```
