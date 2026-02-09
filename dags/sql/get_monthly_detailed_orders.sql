/*
Task 3 - subtask: fetch detailed orders grouped by month
    1. Group entries according to month using DATE_TRUNC 
    2. Count the number of orders per month as monthly_orders
    3. Create a single array of json objects containing all items sold per month as monthly_items
*/

SELECT
    DATE_TRUNC('month', TO_TIMESTAMP(order_date_epoch)) AS month,
    COUNT(DISTINCT order_id) AS monthly_orders,
    -- create a new array containing all items for the month
    json_agg(item) AS monthly_items
FROM 
    detailed_orders
CROSS JOIN 
    LATERAL json_array_elements(items) AS item -- extract json objects to avoid creating an array of arrays of json objects
GROUP BY 
    month
ORDER BY 
    month;