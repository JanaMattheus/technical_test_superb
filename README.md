# Data Engineering Technical Test

This is the technical assessment for a Data Engineering position at Superb. 

## Task 1: Create detailed_orders Table

A PostgresOperator was used to create the detailed_orders table by executing the following steps:

1. Create a new table called detailed_orders if the table does not exist, otherwise truncate the table.
2. Combine order items according to order_id and create an array of json objects called items. This groups items belonging to the same order into a single array.
3. Join the orders table and items column created in 2.
4. Change the order_date format to epoch time and rename to order_date_epoch.

## Task 2: Create order_tracking Table

A PostgresOperator was used to create the order_tracking table by executing the following steps:

1. Create a new table called order_tracking if the table does not exist, otherwise truncate the table.
2. Group entries by status.
3. Count the number of entries per status as order_count.
4. Sum the total_amount per status as total_value.
5. Save the current date & time as last_update.

## Task 3: Create predictions Table

A PythonOperator was used to create the predictions table by performing the following steps:

1. Fetch number of orders and items from detailed_orders table grouped by month.
2. Fetch product_ids grouped by product_category. This will be used to group the monthly items sold according to category.
3. For each month, sum the quantity of the items sold belonging to each product_category. 
4. Predict the orders for next month by computing the Simple Moving Average prediction on the number of orders in previous months.
5. For each product category, predict the number of unit sales for next month by computing the Simple Moving Average prediction on the number of items sold in previous months.
6. Create a new table called predictions if the table does not exist, otherwise truncate the table.
7. Populate the predictions table with the computed predictions.

## Task Dependencies:

A additional PostgresOperator (with task ID check_postgres_connection) is used to check the database connection and is referred to as Task 0 in the comments. All tasks are dependent on Task 0. Task 3 (create_predictions_table) is dependent on Task 1 (create_detailed_orders_table) since it fetches data from the detailed_orders table. Task 2 (create_order_tracking_table) is independent of Task 1 and Task 3. 

![DAG](screenshots/dag.png)

## Task 4: Create Superset Dashboard

Below is a screenshot of the dashboard.

![DAG](screenshots/dashboard.jpg)

The following datasets were used to create the dashboard.

![DAG](screenshots/datasets.png)

### Generation details

The order_tracking table is used to create the following pie charts:

1. Number of orders for each order status.
2. Value of orders for each order status.

The detailed_orders table is used to create the following graphs:

1. Number of order statuses per month
2. Value of order statuses per month
3. Number of customers per month
4. Number of orders per month
5. Value of orders per month

Note that the settings for the detailed_orders dataset had to be changed in order to group by the order_date_epoch column. This was achieved as follows:

Datasets -> Edit detailed_orders -> Columns -> Select 'Is Temporal' and 'Default datetime'

The prediction table is used to create the following:

1. Table of the predicted number of items sold per category for the next month.
2. Number of predicted orders for the next month.

An additional table, named detailed_order_items, was created using the SQL:

```sql
CREATE TABLE detailed_order_items AS 
SELECT 
   i.id,
   i.order_id,
   i.product_id,
   i.quantity,
   i.price,
   p.category,
   o.order_date
FROM 
   order_items i
LEFT JOIN 
   products p ON i.product_id = p.id
LEFT JOIN
   orders o ON i.order_id = o.id;
```

The detailed_order_items consists of the order_item columns, the category column from the product table and the order_date column from the orders table. This table is used to create the following bar graphs:

1. Number of the category items sold per month.
2. Value of the category items sold per month.

## Additional Comments

During the initial setup, the creation of the pre-configured Airflow connection postgres_data failed. The error stated that the connection failed since the Fernet key must be 32 url-safe base64-encoded bytes. This was likely caused by different deployment environments or Docker versions. To address this issue, a new Fernet key was generated to replace the given key in the docker-compose.yml file using:

```bash
python3 -c "from cryptography.fernet import Fernet; key = Fernet.generate_key(); print(key.decode())"
```


