/*
TASK 1: Create detailed_orders table
	1. Create a new table called detailed_orders if the table does not exist, otherwise truncate the table.
    2. Combine order items according to order_id and create an array of json objects called items. This groups items belonging to the same order into a single array.
    3. Join the orders table and items column created in 2.
    4. Change the order_date format to epoch time and rename to order_date_epoch.
*/

DO $$
BEGIN
    -- Check if the table detailed_orders exists in the 'public' schema
    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'detailed_orders') THEN
        -- If it exists, truncate it
        TRUNCATE TABLE public.detailed_orders;
        RAISE NOTICE 'Table detailed_orders truncated.';
    ELSE
        -- If detailed_orders does not exist, create it
        CREATE TABLE public.detailed_orders (
        order_id INTEGER,
        customer_id INTEGER,
        order_date_epoch BIGINT NOT NULL, -- Stores epoch as a big integer
        total_amount DECIMAL,            
        status VARCHAR(100) NOT NULL,
        items JSON
        );
        RAISE NOTICE 'Table detailed_orders created.';
    END IF;
    
    -- Populate detailed_orders table
    INSERT INTO detailed_orders (order_id, customer_id, order_date_epoch, total_amount, status, items)
    SELECT
        o.id AS order_id,
        customer_id, 
        -- convert date format to epoch time
        EXTRACT(EPOCH FROM order_date) AS order_date_epoch, 
        total_amount, 
        status,
        -- build array of json objects containing order item data
        json_agg(
            json_build_object(
                'product_id', i.product_id,
                'quantity', i.quantity,
            'price', i.price
            )
            ORDER BY i.product_id
        ) AS items
    FROM
        orders o
    JOIN
        order_items i ON o.id = i.order_id
    GROUP BY
        o.id;
    RAISE NOTICE 'Table detailed_orders populated.';
END $$;
