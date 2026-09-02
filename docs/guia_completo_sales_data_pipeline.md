# Sales Data Pipeline --- Guia Completo do Projeto

## 1. Visão geral

Este projeto foi construído como um projeto prático de Engenharia de
Dados para demonstrar um pipeline local de vendas de ponta a ponta.

A arquitetura implementada foi:

``` text
Arquivos CSV
    ↓
Python + pandas
    ↓
PostgreSQL em Docker
    ↓
Tabelas Raw
    ↓
dbt
    ↓
Modelos Staging
    ↓
fact_sales
    ↓
Consultas analíticas e testes
```

As principais tecnologias utilizadas foram:

-   Python
-   pandas
-   psycopg2
-   python-dotenv
-   PostgreSQL 16
-   Docker e Docker Compose
-   dbt Core + dbt-postgres
-   SQL
-   Git
-   GitHub
-   VS Code

O objetivo foi manter o projeto simples e didático, mas completo o
suficiente para demonstrar fundamentos importantes de Engenharia de
Dados.

------------------------------------------------------------------------

## 2. Preparação do ambiente

Antes de começar, verificamos se as ferramentas necessárias estavam
instaladas.

Foram validadas as versões de:

``` bash
python --version
git --version
docker --version
docker compose version
```

O ambiente utilizado possuía Python 3.14.6, Git, Docker e Docker Compose
funcionando.

------------------------------------------------------------------------

## 3. Criação do projeto e inicialização do Git

Criamos a pasta principal:

``` bash
mkdir sales-data-pipeline
cd sales-data-pipeline
```

Depois inicializamos o repositório Git:

``` bash
git init
```

A partir desse momento, o projeto passou a ser versionado localmente.

------------------------------------------------------------------------

## 4. Ambiente virtual Python

Tentamos inicialmente:

``` bash
python -m venv .venv
```

A criação travou durante a instalação automática do pip.

Para contornar o problema, criamos o ambiente sem pip:

``` bash
python -m venv .venv --without-pip
```

No PowerShell, ativamos com:

``` powershell
.venv\Scripts\Activate.ps1
```

Depois instalamos o pip manualmente:

``` bash
python -m ensurepip --upgrade
```

O ambiente virtual passou a aparecer como:

``` text
(.venv)
```

Esse ambiente isola as dependências Python do projeto das dependências
globais da máquina.

------------------------------------------------------------------------

## 5. Estrutura inicial

A estrutura do projeto foi organizada aproximadamente assim:

``` text
sales-data-pipeline/
├── data/
├── src/
├── sql/
├── ecommerce_dbt/
├── .venv/
├── .env
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

A pasta `data` recebeu os CSVs, `src` recebeu os scripts Python, `sql`
recebeu o SQL de criação das tabelas e `ecommerce_dbt` recebeu o projeto
dbt.

------------------------------------------------------------------------

## 6. Dados de entrada

O pipeline utiliza quatro arquivos CSV:

``` text
data/
├── customers.csv
├── products.csv
├── orders.csv
└── order_items.csv
```

Eles representam:

-   clientes;
-   produtos;
-   pedidos;
-   itens de cada pedido.

O relacionamento conceitual é:

``` text
customers
    ↓
orders
    ↓
order_items
    ↓
products
```

Um cliente pode realizar pedidos. Um pedido pode conter vários itens.
Cada item referencia um produto.

------------------------------------------------------------------------

## 7. PostgreSQL com Docker

Criamos um `docker-compose.yml` para executar PostgreSQL localmente.

Ao executar inicialmente:

``` bash
docker compose up -d
```

recebemos um erro porque o arquivo de configuração havia sido criado
acidentalmente dentro da pasta `data`.

Depois de corrigir a localização do arquivo, houve outro erro:

``` text
failed to connect to the docker API
```

A causa era o Docker Desktop não estar executando corretamente.

Após iniciar o Docker Desktop, executamos novamente:

``` bash
docker compose up -d
```

E verificamos:

``` bash
docker ps
```

O container apareceu como:

``` text
sales_postgres
```

com a porta:

``` text
5432
```

exposta para a máquina local.

------------------------------------------------------------------------

## 8. Validação do PostgreSQL

Entramos no PostgreSQL diretamente pelo container:

``` bash
docker exec -it sales_postgres psql -U postgres -d ecommerce
```

Validamos:

``` sql
SELECT version();
SELECT current_database();
```

O banco utilizado foi:

``` text
ecommerce
```

e o PostgreSQL estava na versão 16.

Para sair do `psql`:

``` text
\q
```

------------------------------------------------------------------------

## 9. Criação das tabelas Raw

Criamos:

``` text
sql/create_tables.sql
```

com quatro tabelas:

``` sql
CREATE TABLE IF NOT EXISTS raw_customers (
    customer_id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    city VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS raw_products (
    product_id INTEGER PRIMARY KEY,
    product_name VARCHAR(100),
    category VARCHAR(100),
    price NUMERIC(10,2)
);

CREATE TABLE IF NOT EXISTS raw_orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date DATE
);

CREATE TABLE IF NOT EXISTS raw_order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER
);
```

Depois da execução, verificamos no PostgreSQL:

``` text
\dt
```

e encontramos:

``` text
raw_customers
raw_products
raw_orders
raw_order_items
```

Também inspecionamos:

``` text
\d raw_customers
```

para confirmar a estrutura e a chave primária.

------------------------------------------------------------------------

## 10. Configuração das variáveis de ambiente

Criamos um arquivo `.env` com as credenciais locais:

``` env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=postgres
```

Criamos também `.env.example`:

``` env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=your_password
```

O `.env` contém a configuração local real e não deve ser publicado.

O `.env.example` documenta quais variáveis são necessárias sem expor
credenciais.

------------------------------------------------------------------------

## 11. `.gitignore`

Criamos um `.gitignore` para evitar o versionamento de arquivos locais
ou gerados automaticamente.

Entre os itens ignorados:

``` gitignore
.venv/
.env
__pycache__/
*.pyc
logs/
target/
dbt_packages/
```

Isso foi especialmente importante para impedir que o `.env` fosse
enviado ao GitHub.

------------------------------------------------------------------------

# Parte 2 --- Ingestão com Python

## 12. Loader de clientes

Criamos:

``` text
src/load_customers.py
```

O script:

1.  carrega o `.env`;
2.  lê `customers.csv` com pandas;
3.  conecta ao PostgreSQL usando psycopg2;
4.  percorre as linhas;
5.  insere os registros em `raw_customers`;
6.  faz commit;
7.  fecha cursor e conexão.

A conexão utiliza:

``` python
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)
```

A inserção usa:

``` sql
ON CONFLICT (customer_id) DO NOTHING
```

Isso impede que um cliente com a mesma chave primária seja inserido
novamente.

Executamos:

``` bash
python .\src\load_customers.py
```

E verificamos:

``` sql
SELECT * FROM raw_customers;
SELECT COUNT(*) FROM raw_customers;
```

Resultado:

``` text
5 clientes
```

------------------------------------------------------------------------

## 13. Loader de produtos

Criamos:

``` text
src/load_products.py
```

Ele lê:

``` text
data/products.csv
```

e carrega:

``` text
raw_products
```

Também utiliza:

``` sql
ON CONFLICT (product_id) DO NOTHING
```

Depois da execução, validamos:

``` sql
SELECT * FROM raw_products;
SELECT COUNT(*) FROM raw_products;
```

Resultado:

``` text
5 produtos
```

------------------------------------------------------------------------

## 14. Loader de pedidos

Criamos:

``` text
src/load_orders.py
```

Ele carrega:

``` text
data/orders.csv
```

em:

``` text
raw_orders
```

O identificador usado para evitar conflitos é:

``` text
order_id
```

Resultado da validação:

``` text
6 pedidos
```

------------------------------------------------------------------------

## 15. Loader de itens de pedidos

Criamos:

``` text
src/load_order_items.py
```

Durante a primeira execução ocorreu um erro importante:

``` text
psycopg2.ProgrammingError: can't adapt type 'numpy.int64'
```

O pandas havia representado alguns números como `numpy.int64`, enquanto
o psycopg2 não conseguiu adaptar esses valores automaticamente.

A solução foi converter explicitamente os valores para `int` do Python:

``` python
(
    int(row["order_item_id"]),
    int(row["order_id"]),
    int(row["product_id"]),
    int(row["quantity"]),
)
```

Depois da correção, a carga funcionou.

Resultado:

``` text
9 itens de pedidos
```

Essa foi uma dificuldade real encontrada durante o desenvolvimento e é
um bom exemplo de incompatibilidade de tipos entre bibliotecas.

------------------------------------------------------------------------

## 16. Teste de idempotência

Depois de carregar as quatro tabelas, tínhamos:

``` text
raw_customers    → 5
raw_products     → 5
raw_orders       → 6
raw_order_items  → 9
```

Executamos novamente todos os loaders:

``` bash
python .\src\load_customers.py
python .\src\load_products.py
python .\src\load_orders.py
python .\src\load_order_items.py
```

As contagens continuaram:

``` text
5
5
6
9
```

Nenhuma linha foi duplicada.

Isso demonstrou idempotência no cenário implementado.

A combinação responsável por isso foi:

``` text
PRIMARY KEY
+
ON CONFLICT (...) DO NOTHING
```

------------------------------------------------------------------------

# Parte 3 --- dbt

## 17. Instalação do dbt

Instalamos:

``` bash
python -m pip install dbt-postgres
```

Depois verificamos:

``` bash
dbt --version
```

O ambiente ficou com:

``` text
dbt Core: 1.12.3
dbt-postgres: 1.11.0
```

Atualizamos também:

``` bash
python -m pip freeze > requirements.txt
```

------------------------------------------------------------------------

## 18. Inicialização do projeto dbt

Executamos:

``` bash
dbt init ecommerce_dbt
```

Selecionamos PostgreSQL e configuramos:

``` text
host: localhost
port: 5432
user: postgres
dbname: ecommerce
schema: analytics
threads: 1
```

Na primeira tentativa, a conexão falhou:

``` text
password authentication failed for user "postgres"
```

O projeto havia sido criado, mas a senha não estava corretamente
configurada no perfil.

------------------------------------------------------------------------

## 19. `profiles.yml`

O dbt utiliza:

``` text
C:\Users\leona\.dbt\profiles.yml
```

Corrigimos:

``` yaml
pass: postgres
```

Depois executamos:

``` bash
dbt debug
```

E obtivemos:

``` text
Connection test: [OK connection ok]
All checks passed!
```

Isso confirmou a comunicação:

``` text
dbt → PostgreSQL
```

------------------------------------------------------------------------

## 20. Limpeza do projeto dbt

O `dbt init` criou modelos de exemplo dentro de:

``` text
models/example
```

Removemos esses exemplos e criamos:

``` text
models/
├── staging/
└── marts/
```

Também removemos configurações antigas do `dbt_project.yml` que
apontavam para `example`.

Inicialmente o dbt exibiu:

``` text
unused configuration paths
```

Depois da limpeza, o warning desapareceu.

------------------------------------------------------------------------

# Parte 4 --- Sources e Staging

## 21. Declaração das sources

Criamos:

``` text
ecommerce_dbt/models/staging/sources.yml
```

com:

``` yaml
version: 2

sources:
  - name: ecommerce
    schema: public

    tables:
      - name: raw_customers
      - name: raw_products
      - name: raw_orders
      - name: raw_order_items
```

Assim, o dbt passou a reconhecer as tabelas Raw existentes no
PostgreSQL.

Executamos:

``` bash
dbt ls --resource-type source
```

E foram encontradas quatro sources.

------------------------------------------------------------------------

## 22. `source()` no dbt

Nos modelos staging utilizamos chamadas como:

``` sql
{{ source('ecommerce', 'raw_customers') }}
```

`source()` informa ao dbt que aquela tabela é uma fonte externa já
existente no banco, e não um modelo criado pelo próprio dbt.

------------------------------------------------------------------------

## 23. `stg_customers`

Criamos:

``` text
models/staging/stg_customers.sql
```

com:

``` sql
SELECT
    customer_id,
    TRIM(name) AS customer_name,
    TRIM(city) AS city
FROM {{ source('ecommerce', 'raw_customers') }}
```

Aqui fizemos uma pequena padronização:

``` text
name → customer_name
```

e usamos `TRIM()` para remover espaços desnecessários.

Executamos:

``` bash
dbt run --select stg_customers
```

Depois validamos:

``` sql
SELECT * FROM analytics.stg_customers;
```

Foram retornados os cinco clientes.

------------------------------------------------------------------------

## 24. Views e `\dt`

Ao tentar:

``` text
\dt analytics.*
```

o PostgreSQL não encontrou a relação esperada.

Mesmo assim:

``` sql
SELECT * FROM analytics.stg_customers;
```

funcionou.

A razão é que os modelos estavam sendo materializados como views.

Para listar views no `psql`, utilizamos:

``` text
\dv analytics.*
```

------------------------------------------------------------------------

## 25. `stg_products`

Criamos:

``` text
stg_products.sql
```

com:

``` sql
SELECT
    product_id,
    TRIM(product_name) AS product_name,
    TRIM(category) AS category,
    price
FROM {{ source('ecommerce', 'raw_products') }}
```

Depois:

``` bash
dbt run --select stg_products
```

e validamos cinco produtos.

------------------------------------------------------------------------

## 26. `stg_orders`

Criamos:

``` text
stg_orders.sql
```

com:

``` sql
SELECT
    order_id,
    customer_id,
    order_date
FROM {{ source('ecommerce', 'raw_orders') }}
```

Executamos:

``` bash
dbt run --select stg_orders
```

Resultado:

``` text
6 pedidos
```

------------------------------------------------------------------------

## 27. `stg_order_items`

Criamos:

``` text
stg_order_items.sql
```

com:

``` sql
SELECT
    order_item_id,
    order_id,
    product_id,
    quantity
FROM {{ source('ecommerce', 'raw_order_items') }}
```

Executamos:

``` bash
dbt run --select stg_order_items
```

Resultado:

``` text
9 itens
```

Ao final, a camada staging possuía:

``` text
analytics.stg_customers
analytics.stg_products
analytics.stg_orders
analytics.stg_order_items
```

------------------------------------------------------------------------

# Parte 5 --- Camada Mart

## 28. Criação da `fact_sales`

Criamos:

``` text
ecommerce_dbt/models/marts/fact_sales.sql
```

com:

``` sql
SELECT
    o.order_id,
    o.order_date,
    o.customer_id,
    oi.product_id,
    oi.quantity,
    p.price,
    oi.quantity * p.price AS total_value

FROM {{ ref('stg_orders') }} AS o

INNER JOIN {{ ref('stg_order_items') }} AS oi
    ON o.order_id = oi.order_id

INNER JOIN {{ ref('stg_products') }} AS p
    ON oi.product_id = p.product_id
```

Executamos:

``` bash
dbt run --select fact_sales
```

O dbt retornou:

``` text
OK created sql view model analytics.fact_sales
Completed successfully
```

------------------------------------------------------------------------

## 29. `ref()` no dbt

Na `fact_sales`, usamos:

``` sql
{{ ref('stg_orders') }}
{{ ref('stg_order_items') }}
{{ ref('stg_products') }}
```

`ref()` referencia outro modelo dbt e cria uma dependência entre os
modelos.

O grafo conceitual ficou:

``` text
stg_orders ─────────┐
                    │
stg_order_items ────┼──→ fact_sales
                    │
stg_products ───────┘
```

Assim, o dbt entende a ordem das transformações.

------------------------------------------------------------------------

## 30. Estrutura da `fact_sales`

A view resultante possui:

``` text
order_id
order_date
customer_id
product_id
quantity
price
total_value
```

O cálculo principal é:

``` text
total_value = quantity × price
```

Exemplo real do projeto:

``` text
quantity = 2
price = 80.00
total_value = 160.00
```

A `fact_sales` retornou nove linhas, correspondentes aos nove itens de
pedidos.

------------------------------------------------------------------------

# Parte 6 --- Análises

## 31. Receita total

Executamos:

``` sql
SELECT SUM(total_value) AS receita_total
FROM analytics.fact_sales;
```

Resultado:

``` text
R$ 3.830,00
```

------------------------------------------------------------------------

## 32. Receita mensal

Executamos:

``` sql
SELECT
    DATE_TRUNC('month', order_date) AS month,
    SUM(total_value) AS revenue
FROM analytics.fact_sales
GROUP BY 1
ORDER BY 1;
```

Resultado:

``` text
Janeiro/2026   → R$ 1.510,00
Fevereiro/2026 → R$ 2.120,00
Março/2026     → R$   200,00
```

A soma:

``` text
1510 + 2120 + 200 = 3830
```

bate com a receita total.

------------------------------------------------------------------------

## 33. Produtos mais vendidos

Executamos:

``` sql
SELECT
    product_id,
    SUM(quantity) AS units_sold
FROM analytics.fact_sales
GROUP BY product_id
ORDER BY units_sold DESC;
```

Resultado:

``` text
Produto 2 → 4 unidades
Produto 3 → 3 unidades
Produto 1 → 2 unidades
Produto 5 → 1 unidade
Produto 4 → 1 unidade
```

------------------------------------------------------------------------

## 34. Pager do PostgreSQL

Durante uma consulta, o `psql` mostrou:

``` text
(END)
```

Isso ocorreu porque o resultado estava sendo exibido pelo pager.

Para sair do pager usamos:

``` text
q
```

e retornamos para:

``` text
ecommerce=#
```

Esse comportamento não representava erro nos dados.

------------------------------------------------------------------------

# Parte 7 --- Testes de qualidade

## 35. `schema.yml`

Criamos:

``` text
ecommerce_dbt/models/staging/schema.yml
```

e adicionamos testes aos identificadores dos quatro modelos staging.

Exemplo:

``` yaml
- name: stg_customers
  columns:
    - name: customer_id
      tests:
        - unique
        - not_null
```

O mesmo conceito foi aplicado a:

``` text
product_id
order_id
order_item_id
```

------------------------------------------------------------------------

## 36. `not_null`

O teste:

``` text
not_null
```

verifica se a coluna contém valores nulos.

Por exemplo, não queremos:

``` text
customer_id = NULL
```

em uma coluna usada como identificador.

------------------------------------------------------------------------

## 37. `unique`

O teste:

``` text
unique
```

verifica se existem identificadores repetidos.

Por exemplo:

``` text
customer_id = 1
customer_id = 1
```

faria o teste falhar.

------------------------------------------------------------------------

## 38. Execução dos testes

Executamos:

``` bash
dbt test
```

O resultado foi:

``` text
PASS=8
WARN=0
ERROR=0
SKIP=0
TOTAL=8
```

Todos os oito testes passaram.

------------------------------------------------------------------------

## 39. Validação geral do dbt

Executamos também:

``` bash
dbt run
dbt test
dbt ls
```

O projeto possuía:

``` text
5 models
8 data tests
4 sources
```

Modelos:

``` text
fact_sales
stg_customers
stg_order_items
stg_orders
stg_products
```

Sources:

``` text
raw_customers
raw_order_items
raw_orders
raw_products
```

------------------------------------------------------------------------

# Parte 8 --- Documentação

## 40. README principal

Criamos um `README.md` na raiz do projeto.

Ele documenta:

-   objetivo;
-   arquitetura;
-   tecnologias;
-   estrutura;
-   dados de entrada;
-   camada Raw;
-   camada Staging;
-   camada Mart;
-   consultas;
-   testes;
-   como executar;
-   conceitos praticados;
-   resultado.

O objetivo do README é permitir que alguém que encontre o repositório no
GitHub consiga entender o que foi construído e como executar o projeto.

------------------------------------------------------------------------

# Parte 9 --- Git e GitHub

## 41. Revisão antes do commit

Antes de adicionar os arquivos, executamos:

``` bash
git status
```

O `.env` e a `.venv` não apareceram.

Depois:

``` bash
git status --short --untracked-files=all
```

Isso permitiu verificar exatamente quais arquivos seriam versionados.

Também confirmamos que diretórios gerados pelo dbt, como `logs` e
`target`, não seriam enviados.

------------------------------------------------------------------------

## 42. Primeiro commit

Executamos:

``` bash
git add .
git status
git commit -m "feat: create sales data pipeline"
```

O commit foi criado como:

``` text
63c19f2
```

com:

``` text
29 files changed
784 insertions
```

------------------------------------------------------------------------

## 43. Branch principal

Renomeamos a branch de:

``` text
master
```

para:

``` text
main
```

com:

``` bash
git branch -M main
```

------------------------------------------------------------------------

## 44. Repositório remoto

Criamos um repositório público no GitHub chamado:

``` text
sales-data-pipeline
```

Depois conectamos o repositório local ao remoto:

``` bash
git remote add origin <URL_DO_REPOSITORIO>
```

E verificamos:

``` bash
git remote -v
```

------------------------------------------------------------------------

## 45. Primeiro push

Executamos:

``` bash
git push -u origin main
```

Após autenticação no navegador, o Git retornou:

``` text
[new branch] main -> main
branch 'main' set up to track 'origin/main'
```

O projeto ficou publicado no GitHub.

------------------------------------------------------------------------

# Parte 10 --- Como retomar o projeto depois de fechar tudo

Durante o desenvolvimento, fechamos o ambiente algumas vezes.

Para retomar o projeto, o fluxo utilizado foi:

## Abrir a raiz

``` powershell
cd C:\Users\leona\sales-data-pipeline
```

## Abrir o VS Code

``` powershell
code .
```

## Ativar o ambiente virtual

No PowerShell:

``` powershell
.venv\Scripts\Activate.ps1
```

No CMD:

``` bat
.venv\Scripts\activate.bat
```

## Subir PostgreSQL

``` bash
docker compose up -d
```

## Verificar container

``` bash
docker ps
```

## Entrar no projeto dbt

``` bash
cd ecommerce_dbt
```

## Testar conexão

``` bash
dbt debug
```

Resultado esperado:

``` text
Connection test: [OK connection ok]
All checks passed!
```

Isso permite continuar o desenvolvimento sem recriar o banco ou o
projeto.

------------------------------------------------------------------------

# Parte 11 --- Arquitetura final

A arquitetura final pode ser representada assim:

``` text
┌──────────────────────────────────────────────┐
│                 DATA SOURCES                 │
│                                              │
│ customers.csv     products.csv               │
│ orders.csv        order_items.csv            │
└───────────────────────┬──────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────┐
│                PYTHON INGESTION              │
│                                              │
│ pandas + psycopg2 + python-dotenv             │
│                                              │
│ load_customers.py                            │
│ load_products.py                             │
│ load_orders.py                               │
│ load_order_items.py                          │
└───────────────────────┬──────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────┐
│            POSTGRESQL — RAW LAYER            │
│                                              │
│ raw_customers                                │
│ raw_products                                 │
│ raw_orders                                   │
│ raw_order_items                              │
└───────────────────────┬──────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────┐
│                  DBT STAGING                 │
│                                              │
│ stg_customers                                │
│ stg_products                                 │
│ stg_orders                                   │
│ stg_order_items                              │
└───────────────────────┬──────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────┐
│                   DBT MART                   │
│                                              │
│                  fact_sales                  │
└───────────────────────┬──────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────┐
│                   ANALYTICS                  │
│                                              │
│ Receita total                                │
│ Receita mensal                               │
│ Produtos mais vendidos                       │
└──────────────────────────────────────────────┘
```

------------------------------------------------------------------------

# Parte 12 --- Responsabilidade de cada tecnologia

## Python

Responsável pela ingestão:

``` text
CSV → PostgreSQL
```

## pandas

Responsável pela leitura dos CSVs em DataFrames.

## psycopg2

Responsável pela comunicação entre Python e PostgreSQL.

## python-dotenv

Responsável por carregar as configurações do `.env`.

## PostgreSQL

Responsável pelo armazenamento relacional dos dados.

## Docker

Responsável por executar o PostgreSQL em um ambiente isolado e
reproduzível.

## dbt

Responsável pelas transformações SQL, organização das dependências e
testes de qualidade.

## Git

Responsável pelo versionamento do código.

## GitHub

Responsável por hospedar publicamente o repositório para portfólio.

------------------------------------------------------------------------

# Parte 13 --- Conceitos aprendidos

## Pipeline de dados

Uma sequência de etapas que transporta e transforma dados desde a origem
até um formato útil.

Neste projeto:

``` text
CSV → Python → PostgreSQL → dbt → Analytics
```

## Raw

Camada próxima dos dados originais.

## Staging

Camada intermediária usada para limpeza e padronização.

## Mart

Camada preparada para consumo analítico.

## Tabela fato

Tabela que representa eventos mensuráveis de negócio.

No projeto:

``` text
fact_sales
```

representa itens vendidos e contém:

``` text
quantity
price
total_value
```

## Idempotência

Capacidade de executar novamente um processo sem gerar efeitos
indesejados, como duplicações.

## Chave primária

Identificador único de uma linha.

## `ON CONFLICT`

Mecanismo PostgreSQL usado no projeto para impedir reinserções de IDs já
existentes.

## `source()`

Referência dbt para uma tabela externa/raw.

## `ref()`

Referência dbt para outro modelo dbt, criando dependências no grafo.

## Testes de dados

Validações automáticas de qualidade.

Neste projeto:

``` text
unique
not_null
```

------------------------------------------------------------------------

# Parte 14 --- Problemas encontrados e soluções

O projeto não foi construído sem erros. Alguns problemas importantes
apareceram.

## Problema 1 --- criação do ambiente virtual travando

Erro durante `ensurepip`.

Solução:

``` bash
python -m venv .venv --without-pip
python -m ensurepip --upgrade
```

## Problema 2 --- Docker Compose sem configuração

Mensagem:

``` text
no configuration file provided
```

Causa: `docker-compose.yml` estava na pasta errada.

Solução: colocar o arquivo na raiz do projeto.

## Problema 3 --- Docker daemon indisponível

Mensagem relacionada a:

``` text
dockerDesktopLinuxEngine
```

Solução: iniciar corretamente o Docker Desktop.

## Problema 4 --- `numpy.int64`

Mensagem:

``` text
can't adapt type 'numpy.int64'
```

Solução:

``` python
int(row["..."])
```

antes de enviar os números ao psycopg2.

## Problema 5 --- senha do dbt

Mensagem:

``` text
password authentication failed for user "postgres"
```

Solução: corrigir `profiles.yml`.

## Problema 6 --- warnings no `dbt_project.yml`

Após apagar os exemplos, configurações antigas continuaram referenciando
`models/example`.

Solução: remover configurações não utilizadas.

## Problema 7 --- `\dt` não mostrando staging

Os modelos eram views.

Solução:

``` text
\dv analytics.*
```

## Problema 8 --- SQL executado no PowerShell

Depois de sair do `psql`, um `SELECT` foi digitado diretamente no
PowerShell.

O PowerShell tentou interpretar `SELECT` como `Select-Object`.

Aprendizado:

``` text
SQL → dentro do psql
dbt/docker/python/git → terminal
```

## Problema 9 --- `(END)` no PostgreSQL

O pager estava exibindo o resultado.

Solução:

``` text
q
```

para voltar ao prompt do `psql`.

------------------------------------------------------------------------

# Parte 15 --- Estado final do projeto

Ao final, o pipeline possui:

``` text
4 arquivos CSV
4 scripts de ingestão Python
4 tabelas Raw
4 models Staging
1 model Mart
4 dbt Sources
8 testes dbt
3 análises principais
1 PostgreSQL containerizado
1 repositório Git
1 repositório GitHub público
```

Os testes terminaram com:

``` text
PASS=8
WARN=0
ERROR=0
```

A `fact_sales` possui:

``` text
9 linhas
```

e a receita total dos dados de exemplo é:

``` text
R$ 3.830,00
```

------------------------------------------------------------------------

# Parte 16 --- Como explicar o projeto em uma entrevista

Uma versão curta pode ser:

> Desenvolvi um pipeline local de dados de vendas. Os dados começam em
> quatro arquivos CSV e são ingeridos com Python e pandas. Uso psycopg2
> para carregar esses dados em tabelas raw no PostgreSQL, que está
> executando em Docker. Depois utilizo dbt para criar uma camada staging
> e uma tabela fato chamada fact_sales, que combina pedidos, itens e
> produtos e calcula o valor das vendas. Também implementei testes
> unique e not_null no dbt e consultas para receita total, receita
> mensal e produtos mais vendidos. Para evitar duplicações nas cargas,
> utilizei chaves primárias e ON CONFLICT DO NOTHING. O projeto foi
> versionado com Git e publicado no GitHub.

Uma versão ainda mais curta:

> É um pipeline CSV → Python → PostgreSQL → dbt → Analytics, com
> ingestão idempotente, modelagem Raw/Staging/Mart e testes de
> qualidade.

------------------------------------------------------------------------

# Parte 17 --- O que foi aprendido

Mais importante que simplesmente ter os arquivos funcionando, o projeto
permitiu praticar o fluxo completo:

``` text
Receber dados
    ↓
Ingerir
    ↓
Armazenar
    ↓
Transformar
    ↓
Testar
    ↓
Analisar
    ↓
Documentar
    ↓
Versionar
    ↓
Publicar
```

Isso conecta várias ferramentas em um único pipeline e demonstra
fundamentos importantes para uma primeira experiência prática em
Engenharia de Dados.

O projeto foi mantido propositalmente simples, sem adicionar tecnologias
distribuídas ou orquestradores desnecessários para o escopo. O foco foi
entender bem os fundamentos e conseguir explicar as decisões tomadas.
