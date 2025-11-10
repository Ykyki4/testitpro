SELECT
    parent.name AS parent_category,
    COUNT(child.id) AS child_count
FROM
    category parent
    LEFT JOIN category child ON parent.id = child.parent_id
WHERE
    parent.parent_id IS NULL
GROUP BY
    parent.id, parent.name;