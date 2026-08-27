SELECT
    customer_id,
    TRIM(name) AS customer_name,
    TRIM(city) AS city
FROM {{ source('ecommerce', 'raw_customers') }}