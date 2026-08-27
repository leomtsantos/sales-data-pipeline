import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv


load_dotenv()


df = pd.read_csv("data/order_items.csv")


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
        INSERT INTO raw_order_items (
            order_item_id,
            order_id,
            product_id,
            quantity
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (order_item_id) DO NOTHING
        """,
      (
    int(row["order_item_id"]),
    int(row["order_id"]),
    int(row["product_id"]),
    int(row["quantity"]),
),
    )


conn.commit()

cursor.close()
conn.close()


print("Order items carregados com sucesso.")