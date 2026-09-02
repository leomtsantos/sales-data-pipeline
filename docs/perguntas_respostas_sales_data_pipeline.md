# Perguntas e Respostas --- Sales Data Pipeline

Material de revisão para entrevistas sobre o projeto **Sales Data
Pipeline**.

## 1. Qual era o objetivo do projeto?

O objetivo era construir um pipeline simples de dados de vendas para
praticar fundamentos de Engenharia de Dados: ingestão de CSV, carga em
PostgreSQL, transformação com dbt, modelagem básica, consultas
analíticas e execução local com Docker.

**Resposta para entrevista:**

> O objetivo foi construir um pipeline local de vendas, começando com
> arquivos CSV, fazendo a ingestão com Python, armazenando os dados no
> PostgreSQL e usando dbt para transformar os dados em modelos
> analíticos.

## 2. Qual é a arquitetura do projeto?

``` text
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

**Resposta:**

> Os arquivos CSV são a fonte. O Python faz a ingestão e carrega os
> dados no PostgreSQL. Depois o dbt lê as tabelas raw, cria modelos
> staging e, por fim, a fact_sales para análise.

## 3. Por que usar PostgreSQL?

> Usei PostgreSQL porque é um banco relacional muito utilizado, suporta
> SQL de forma robusta, funciona bem localmente com Docker e é
> suficiente para um projeto desse porte. Também facilita a integração
> com Python e dbt.

## 4. Qual é a diferença entre tabela raw e tabela analítica?

> As tabelas raw armazenam os dados próximos ao formato original
> recebido dos CSVs. Já as tabelas analíticas são criadas depois das
> transformações e são estruturadas para responder perguntas de negócio.

Raw: `raw_customers`, `raw_products`, `raw_orders`, `raw_order_items`.

Transformadas/analíticas: `stg_customers`, `stg_products`, `stg_orders`,
`stg_order_items`, `fact_sales`.

## 5. O que é a camada staging?

> A camada staging é uma camada intermediária. Ela recebe os dados raw e
> faz pequenas limpezas e padronizações antes que os dados sejam usados
> em modelos analíticos.

Exemplo: `TRIM(name) AS customer_name` em `stg_customers`.

## 6. Por que colocar as transformações no dbt?

> Usei dbt porque ele permite organizar transformações SQL como modelos,
> controlar dependências entre eles, criar testes de qualidade e manter
> a lógica analítica separada da ingestão.

Resumo: **Python faz a ingestão; dbt faz a transformação.**

## 7. O que é `source()` no dbt?

> `source()` é usado para referenciar tabelas externas ao dbt, como as
> tabelas raw que já existem no PostgreSQL. Isso permite que o dbt saiba
> de onde os dados estão vindo.

Exemplo: `{{ source('ecommerce', 'raw_customers') }}`.

## 8. O que é `ref()` no dbt?

> `ref()` é usado para referenciar outro modelo dbt. Além de resolver o
> nome correto da tabela ou view, ele cria uma dependência entre os
> modelos.

Exemplo: `{{ ref('stg_orders') }}`.

## 9. O que é idempotência?

> Idempotência significa que eu posso executar o mesmo processo
> novamente sem criar efeitos indesejados diferentes, como duplicar
> registros.

No projeto, os loaders foram executados novamente e as quantidades
continuaram 5 clientes, 5 produtos, 6 pedidos e 9 itens.

## 10. Para que serve o `ON CONFLICT`?

> O `ON CONFLICT DO NOTHING` evita inserir novamente um registro quando
> a chave primária já existe. Isso ajuda a evitar duplicação quando o
> loader é executado mais de uma vez.

## 11. Como você evita duplicação no pipeline?

> Nas tabelas raw, os IDs principais são chaves primárias. Durante a
> carga, uso `ON CONFLICT DO NOTHING`. Assim, se um registro com aquele
> ID já existir, ele não é inserido novamente.

## 12. O que é uma tabela fato?

> Uma tabela fato armazena eventos ou medidas de negócio que podem ser
> analisadas. No meu projeto, a `fact_sales` representa itens vendidos e
> contém medidas como quantidade, preço e valor total.

## 13. Por que `fact_sales` é uma tabela fato?

> Ela é uma fato porque representa eventos de venda e contém medidas
> quantitativas, como `quantity`, `price` e `total_value`, que podem ser
> agregadas para gerar análises.

## 14. Como você calcula o valor de uma venda?

> Multiplico a quantidade comprada pelo preço do produto.

`total_value = quantity × price`

## 15. Quais análises você fez?

-   Receita total: **R\$ 3.830,00**.
-   Receita por mês: janeiro R\$ 1.510,00; fevereiro R\$ 2.120,00; março
    R\$ 200,00.
-   Produtos mais vendidos: produto 2 com 4 unidades, produto 3 com 3,
    produto 1 com 2, produtos 5 e 4 com 1 unidade cada.

## 16. Que testes você criou no dbt?

> Criei testes `not_null` e `unique` nos principais IDs dos modelos
> staging.

Resultado: `PASS=8 WARN=0 ERROR=0`.

## 17. O que o teste `not_null` verifica?

> Verifica se uma coluna possui valores nulos. Por exemplo, não queremos
> um `customer_id` igual a `NULL`.

## 18. O que o teste `unique` verifica?

> Verifica se um valor aparece mais de uma vez em uma coluna que deveria
> ser única.

## 19. Por que usar Docker?

> Usei Docker para rodar o PostgreSQL de maneira isolada e reproduzível,
> sem precisar instalar e configurar o banco diretamente no sistema
> operacional. Com o `docker-compose.yml`, outra pessoa consegue subir
> uma estrutura equivalente com poucos comandos.

## 20. Para que serve o volume do Docker?

> O volume mantém os dados do PostgreSQL persistidos mesmo quando o
> container é parado ou recriado.

## 21. Para que serve o `.env`?

> O `.env` armazena configurações que não quero deixar diretamente no
> código, como host, porta, usuário, banco e senha.

## 22. Por que o `.env` não vai para o GitHub?

> Porque ele pode conter credenciais ou informações sensíveis. Por isso
> ele está no `.gitignore`. O projeto publica um `.env.example` para
> mostrar quais variáveis precisam ser configuradas.

## 23. Qual é o papel do Python nesse pipeline?

> O Python é responsável pela ingestão. Ele lê os arquivos CSV com
> pandas e usa psycopg2 para inserir os registros no PostgreSQL.

Fluxo: `CSV → pandas → psycopg2 → PostgreSQL`.

## 24. Qual é o papel do pandas?

> Uso pandas para ler os arquivos CSV e trabalhar com os dados em
> DataFrames antes da inserção no banco.

Exemplo: `pd.read_csv("data/customers.csv")`.

## 25. Qual é o papel do psycopg2?

> É a biblioteca usada pelo Python para abrir uma conexão com PostgreSQL
> e executar comandos SQL.

## 26. O que aconteceria se você executasse o pipeline duas vezes?

> No cenário atual, as tabelas raw não duplicariam os registros
> existentes porque os IDs são chaves primárias e usamos
> `ON CONFLICT DO NOTHING`.

## 27. Por que você não fez tudo em Python?

> Separei responsabilidades. Python ficou responsável pela ingestão e
> dbt/SQL pelas transformações. Isso deixa o pipeline mais organizado e
> facilita manutenção e testes.

## 28. Por que não fazer tudo diretamente no PostgreSQL?

> Porque o objetivo era praticar um fluxo de Engenharia de Dados com
> diferentes responsabilidades: Python na ingestão, PostgreSQL no
> armazenamento e dbt na transformação/modelagem.

## 29. Qual foi a maior dificuldade durante o projeto?

> Uma dificuldade foi lidar com tipos do pandas ao inserir dados com
> psycopg2. Em `order_items`, alguns valores estavam como `numpy.int64`,
> e o psycopg2 não conseguia adaptá-los. Resolvi convertendo
> explicitamente os valores para `int` antes do INSERT.

## 30. Se você tivesse mais tempo, o que melhoraria?

> Eu adicionaria testes de relacionamento entre os modelos, melhoraria
> tratamento de erros e logs nos loaders e poderia criar novas tabelas
> analíticas, como vendas por cliente ou por categoria.

# As 8 perguntas mais importantes

1.  Explique a arquitetura do pipeline.
2.  Qual a diferença entre raw e staging?
3.  O que é idempotência?
4.  Para que serve `ON CONFLICT`?
5.  O que `source()` faz no dbt?
6.  O que `ref()` faz no dbt?
7.  Por que `fact_sales` é uma tabela fato?
8.  Como você garante qualidade dos dados?

> Dica: não decore as respostas palavra por palavra. Entenda os
> conceitos e explique com suas próprias palavras.
