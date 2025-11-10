SELECT
    c.name AS customer_name,
    SUM(oi.quantity * n.price) AS total_amount
FROM
    customer c
    JOIN "order" o ON c.id = o.customer_id
    JOIN orderitem oi ON o.id = oi.order_id
    JOIN nomenclature n ON oi.nomenclature_id = n.id
GROUP BY
    c.id, c.name;