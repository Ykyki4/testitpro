SELECT
    n.name AS product_name,
    root_cat.name AS category_level_1,
    SUM(oi.quantity) AS total_sold_quantity
FROM
    orderitem oi
    JOIN nomenclature n ON oi.nomenclature_id = n.id
    JOIN "order" o ON oi.order_id = o.id
    JOIN category cat ON n.category_id = cat.id
    JOIN (
        WITH RECURSIVE category_hierarchy AS (
            SELECT id, name, parent_id, id AS root_id
            FROM category
            WHERE parent_id IS NULL
            UNION ALL
            SELECT c.id, c.name, c.parent_id, ch.root_id
            FROM category c
            JOIN category_hierarchy ch ON c.parent_id = ch.id
        )
        SELECT id, name, root_id
        FROM category_hierarchy
    ) cat_with_root ON cat.id = cat_with_root.id
    JOIN category root_cat ON cat_with_root.root_id = root_cat.id
WHERE
    o.created_at::TIMESTAMP >= date_trunc('month', CURRENT_TIMESTAMP - INTERVAL '1 month')
    AND o.created_at::TIMESTAMP < date_trunc('month', CURRENT_TIMESTAMP)
GROUP BY
    n.id, n.name, root_cat.id, root_cat.name
ORDER BY
    total_sold_quantity DESC
LIMIT 5;
