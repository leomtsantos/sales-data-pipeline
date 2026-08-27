import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv


load_dotenv()


df = pd.read_csv("data/orders.csv")


conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)


cursor = conn.cursor()


for _, row in df.iterrows():
    cursor.execute(
        """
        INSERT INTO raw_orders (
            order_id,
            customer_id,
            order_date
        )
        VALUES (%s, %s, %s)
        ON CONFLICT (order_id) DO NOTHING
        """,
        (
            row["order_id"],
            row["customer_id"],
            row["order_date"],
        ),
    )


conn.commit()

cursor.close()
conn.close()


print("Orders carregados com sucesso.")