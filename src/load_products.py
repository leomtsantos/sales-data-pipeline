import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv


load_dotenv()


df = pd.read_csv("data/products.csv")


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
        INSERT INTO raw_products (
            product_id,
            product_name,
            category,
            price
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (product_id) DO NOTHING
        """,
        (
            row["product_id"],
            row["product_name"],
            row["category"],
            row["price"],
        ),
    )


conn.commit()

cursor.close()
conn.close()


print("Products carregados com sucesso.")