/*
TASK 2: create order_tracking table
    1. Create a new table called order_tracking if the table does not exist, otherwise truncate the table.
    2. Group entries by status.
    3. Count the number of entries per status as order_count.
    4. Sum the total_amount per status as total_value.
    5. Save the current date & time as last_update.
*/

DO $$
BEGIN
    -- Check if the table order_tracking exists in the 'public' schema
    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'order_tracking') THEN
        -- If it exists, truncate it
        TRUNCATE TABLE public.order_tracking;
        RAISE NOTICE 'Table order_tracking truncated.';
    ELSE
        -- If order_tracking does not exist, create it
        CREATE TABLE public.order_tracking (
        status VARCHAR(100) NOT NULL, 
        order_count INTEGER,
        total_value INTEGER, 
        last_update TIMESTAMPTZ NOT NULL
        );
        RAISE NOTICE 'Table order_tracking created.';
    END IF;
    
    -- Populate order_tracking table
    INSERT INTO order_tracking (status, order_count, total_value, last_update)
    SELECT 
        status,
        COUNT(id) AS order_count, 
        SUM(total_amount) AS total_value,
        CURRENT_TIMESTAMP AS last_update
    FROM 
        orders o
    GROUP BY 
        status;
    RAISE NOTICE 'Table order_tracking populated.';
END $$