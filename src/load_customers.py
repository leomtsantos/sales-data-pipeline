import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv


# Carrega as variáveis definidas no arquivo .env
load_dotenv()


# Lê o arquivo CSV de clientes
df = pd.read_csv("data/customers.csv")


# Abre uma conexão com o PostgreSQL
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)


# Cria um cursor para executar comandos SQL
cursor = conn.cursor()


# Percorre cada linha do DataFrame
for _, row in df.iterrows():
    cursor.execute(
        """
        INSERT INTO raw_customers (
            customer_id,
            name,
            city
        )
        VALUES (%s, %s, %s)
        ON CONFLICT (customer_id) DO NOTHING
        """,
        (
            row["customer_id"],
            row["name"],
            row["city"],
        ),
    )


# Confirma as alterações no banco
conn.commit()


# Fecha cursor e conexão
cursor.close()
conn.close()


print("Customers carregados com sucesso.")