/*
Task 3 - subtask: create predictions table
    1. Create a new table called predictions if the table does not exist, otherwise truncate the table.
*/

DO $$
BEGIN
    -- Check if the table predictions exists in the 'public' schema
    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'predictions') THEN
        -- If it exists, truncate it
        TRUNCATE TABLE public.predictions;
        RAISE NOTICE 'Table predictions truncated.';
    ELSE
        -- If predictions does not exist, create it
        CREATE TABLE public.predictions (
        name VARCHAR(100) NOT NULL, 
        amount INTEGER
        );
        RAISE NOTICE 'Table predictions created.';
    END IF;
END $$