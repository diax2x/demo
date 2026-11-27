WITH costs AS (
    SELECT
        specifications.product_code,
        specifications.quantity * materials.price AS cost
    FROM specifications
    JOIN materials ON materials.code = specifications.material_code

    UNION ALL

    SELECT
        product_operations.product_code,
        product_operations.quantity * operations.price
    FROM product_operations
    JOIN operations ON operations.code = product_operations.operation_code
),
product_cost AS (
    SELECT product_code, SUM(cost) AS cost
    FROM costs
    GROUP BY product_code
)
SELECT
    orders.order_number,
    orders.order_date,
    customers.name,
    ROUND(SUM(order_items.quantity * order_items.price), 2) AS sale_total,
    ROUND(SUM(order_items.quantity * COALESCE(product_cost.cost, 0)), 2)
        AS production_total
FROM orders
JOIN customers ON customers.id = orders.customer_id
JOIN order_items ON order_items.order_number = orders.order_number
LEFT JOIN product_cost ON product_cost.product_code = order_items.product_code
GROUP BY orders.order_number, orders.order_date, customers.name
ORDER BY orders.order_number;

-- specifications — расход материалов на одно изделие.
-- materials — материалы и цены на них.
-- product_operations — количество операций на одно изделие.
-- operations — производственные операции и цены на них.
-- orders — номера, даты заказов и ссылки на заказчиков.
-- customers — заказчики.
-- order_items — изделия в заказах, их количество и цена продажи.
-- costs — временный результат: затраты материалов и операций.
-- product_cost — временный результат: стоимость изготовления одного изделия.
-- sale_total — сумма продажи заказа.
-- production_total — производственная стоимость заказа.
