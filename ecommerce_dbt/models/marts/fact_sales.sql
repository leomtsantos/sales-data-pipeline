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