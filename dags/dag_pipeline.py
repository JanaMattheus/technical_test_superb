# -*- coding: utf-8 -*-
"""
Created on Wed Feb  4 15:11:46 2026

@author: lawja
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.operators.python import PythonOperator
from airflow.exceptions import AirflowFailException
import psycopg2
import pandas as pd
from collections import defaultdict
import os

# Default arguments for the DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime.now(), # start DAG form current date to avoid triggering the DAG twice on the first trigger request
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 0,
}

# Define the DAG
dag = DAG(
    'practical_test_tasks',
    default_args=default_args,
    description='Tasks relating to the practical test',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['tasks', 'postgres'],
)

# =============================================================================
# Functions
# =============================================================================
    
'''
Task 3:
        1. Fetch number of orders and items form detailed_orders grouped by month.
        2. Fetch product_ids grouped by product_category. This will be used to group the monthly items sold according to category.
        3. For each month, count the number of product_ids belonging to each product_category. 
        4. Predict the orders for next month by computing the Simple Moving Average prdiction on the number of orders in previous months.
        5. For ech product category, predict the number of unit sales for next month by computing the Simple Moving Average prdiction on the number of items sold in previous months.
        6. Create a new table called predictions if the table does not exist, otherwise truncate the table.
        7. Populate the predictions table with the computed predictions.
'''
def compute_predictions():
    # read SQL queries from files
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sql', 'get_monthly_detailed_orders.sql'), 'r') as f:
            sql_month_data_query = f.read()
    except IOError as e:
        print(f"Error reading get_monthly_detailed_orders.sql file: {e}")
        raise
        return
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sql', 'get_product_category_ids.sql'), 'r') as f:
            sql_product_category_query = f.read()
    except IOError as e:
        print(f"Error reading get_product_category_ids.sql file: {e}")
        raise
        return
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sql', 'create_predictions_table.sql'), 'r') as f:
            sql_create_table = f.read()
    except IOError as e:
        print(f"Error reading create_predictions_table.sql file: {e}")
        raise
        return
        
    pg_hook = PostgresHook(postgres_conn_id='postgres_data')
    # get total orders and all items sold per month
    month_data = pg_hook.get_records(sql_month_data_query)  
    # get product ids for each product category
    category_data = pg_hook.get_records(sql_product_category_query)  
    
    # get montly totals for the orders and product categories
    order_totals = []
    category_totals = defaultdict(list)
    for d in month_data:
        # get total orders per month
        order_totals.append(d[1])     
        # get monthly sales per product category        
        # convert array of json objects containing monthly items sold to DataFrame
        df = pd.DataFrame(d[2])
        # compute monthly units sold for all product categories 
        for c in category_data:
            # filter for the category's product_ids             
            filtered_df = df[df['product_id'].isin(c[1])]
            # compute the monthly units sold for the category
            category_totals[c[0]].append(filtered_df['quantity'].sum())
    
    # compute Simple Moving Average prdiction for the number of orders and product categories
    predictions = []
    predictions.append(( "monthly_orders_prediction", round(sum(order_totals)/len(order_totals)) ))
    print(f"{predictions[-1][0]}: {predictions[-1][1]}")
    for c in category_data:
        predictions.append(( "category_" + c[0] + "_prediction", round(sum(c[1])/len(c[1])) ))
        print(f"{predictions[-1][0]}: {predictions[-1][1]}")
    # Cceate predictions table if the it does not exist, otherwise truncate the table.
    pg_hook.run(sql_create_table)
    # save predictions in prediction table
    pg_hook.insert_rows(table='predictions', rows=predictions, target_fields=['name', 'amount'])
    
    return predictions

# =============================================================================
# Tasks
# =============================================================================

# Task 0: check database connection
check_connection = PostgresOperator(
    task_id = 'check_postgres_connection',
    postgres_conn_id = 'postgres_data',
    sql = "SELECT version();",
    dag = dag,
)

# Task 1: Create detailed orders table
# See sql/create_detailed_orders_table.sql for more details
create_detailed_orders = PostgresOperator(
    task_id = 'create_detailed_orders_table',
    postgres_conn_id = 'postgres_data',
    sql = "sql/create_detailed_orders_table.sql",
    dag = dag,
)

# Task 2: Create detailed orders table
# See sql/create_order_tracking_table.sql for more details
create_order_tracking = PostgresOperator(
    task_id = 'create_order_tracking_table',
    postgres_conn_id = 'postgres_data',
    sql = "sql/create_order_tracking_table.sql",
    dag = dag,
)

# Task 3: Create predictions table
get_predictions = PythonOperator(
    task_id = 'create_predictions_table',
    python_callable = compute_predictions,
    dag = dag,
)

# =============================================================================
# Task dependencies
# =============================================================================

'''
All tasks are dependent on check_connection.
get_predictions is dependent on create_detailed_orders.
create_order_tracking is independent of create_detailed_orders and get_predictions
'''
check_connection >> create_detailed_orders 
check_connection >> create_order_tracking 
check_connection >> create_detailed_orders >> get_predictions


