/*
Task 3 - subtask: fetch product ids belonging to each product category
    1. Group product ids according to product categories as product_ids 
*/

SELECT 
    category,
    ARRAY_AGG(id ORDER BY id ASC) AS product_ids
FROM 
    products p
GROUP BY 
    category;