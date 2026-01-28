
from google.cloud import bigquery
import pandas as pd
import subprocess
from typing import List
from .interfaces import IDataWarehouse
from .config import Config

class BigQueryService(IDataWarehouse):
    """Service for handling BigQuery operations."""
    
    def __init__(self, config: Config):
        self.config = config
        self.client = bigquery.Client(project=config.PROJECT_ID)

    def create_connection(self) -> None:
        print("\n--- Creating BigQuery Connection ---")
        try:
            subprocess.run([
                "bq", "mk", "--connection",
                "--connection_type=CLOUD_RESOURCE",
                f"--location={self.config.LOCATION}",
                self.config.CONNECTION_ID
            ], check=True, capture_output=True)
            print(f"Connection '{self.config.CONNECTION_ID}' created successfully.")
        except subprocess.CalledProcessError as e:
            if "already exists" in str(e.stderr):
                print(f"Connection '{self.config.CONNECTION_ID}' already exists.")
            else:
                print(f"Warning: 'bq mk' command failed. {e.stderr}")
        except FileNotFoundError:
            print("Warning: 'bq' command not found.")

    def create_dataset(self) -> None:
        print("\n--- Creating Dataset ---")
        dataset_id = self.config.DATASET_ID
        sql_create_schema = f"""
        CREATE SCHEMA IF NOT EXISTS `{dataset_id}`
        OPTIONS(location="{self.config.LOCATION}");
        """
        try:
            self.client.query(sql_create_schema).result()
            print(f"Dataset {dataset_id} checked/created.")
        except Exception as e:
            print(f"Error creating dataset: {e}")

    def load_table(self, table_name: str, uri: List[str], schema: str = None) -> None:
        # Note: Implementing the specific load logic for customer reviews as per requirement
        print(f"\n--- Loading Table: {table_name} ---")
        # Construct the URIs string manually for the SQL query
        uris_formatted = str(uri) 
        
        sql_load_data = f"""
        LOAD DATA OVERWRITE `{self.config.DATASET_ID}.{table_name}`
        (customer_review_id INT64, customer_id INT64, location_id INT64, review_datetime DATETIME, review_text STRING, social_media_source STRING, social_media_handle STRING)
        FROM FILES (
          format = 'CSV',
          uris = {uris_formatted});
        """
        try:
            self.client.query(sql_load_data).result()
            print(f"Table {table_name} loaded.")
        except Exception as e:
            print(f"Error loading table: {e}")

    def execute_query(self, query: str) -> pd.DataFrame:
        try:
            return self.client.query(query).result().to_dataframe()
        except Exception as e:
            print(f"Error executing query: {e}")
            return pd.DataFrame() # Return empty DF on error

    def CREATE_MODEL(self, model_name: str, connection_name: str, endpoint: str) -> None:
        print(f"\n--- Creating Model: {model_name} ---")
        sql_create_model = f"""
        CREATE OR REPLACE MODEL `{self.config.DATASET_ID}.{model_name}`
        REMOTE WITH CONNECTION `{self.config.LOCATION}.{connection_name}`
        OPTIONS (endpoint = '{endpoint}')
        """
        try:
            self.client.query(sql_create_model).result()
            print(f"Model {model_name} created.")
        except Exception as e:
            print(f"Error creating model: {e}")
