SELECT
    order_item_id,
    order_id,
    product_id,
    quantity
FROM {{ source('ecommerce', 'raw_order_items') }}