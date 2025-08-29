import pandas as pd
import getpass
import os
from pysnc import ServiceNowClient
from sqlalchemy import create_engine

# --- Configuration ---
INSTANCE_URL = 'https://dev201173.service-now.com' 
USERNAME = 'admin'

def fetch_servicenow_incidents(instance, user, password):
    # This function remains the same
    print(f"Connecting to {instance}...")
    try:
        client = ServiceNowClient(instance, (user, password))
        gr = client.GlideRecord('incident')
        gr.add_query('active', 'true')
        gr.query()
        incidents_list = []
        print("Successfully connected. Fetching incident records...")
        for r in gr:
            incident_data = {
                'number': r.number,
                'short_description': r.short_description,
                'caller': r.get_display_value('caller_id'),
                'category': r.category,
                'state': r.get_display_value('state'),
                'priority': r.get_display_value('priority'),
                'created_on': r.get_display_value('sys_created_on'),
                'updated_on': r.get_display_value('sys_updated_on')
            }
            incidents_list.append(incident_data)
        print(f"Successfully fetched {len(incidents_list)} active incident records.")
        return pd.DataFrame(incidents_list)
    except Exception as e:
        print(f"An error occurred during data extraction: {e}")
        return None

def load_data_to_postgres(df, db_connection_string):
    """Loads a pandas DataFrame into the PostgreSQL database using a connection string."""
    if df is None or df.empty:
        print("No data to load. Skipping database insertion.")
        return
    print("Connecting to cloud PostgreSQL to load data...")
    try:
        db_engine = create_engine(db_connection_string)
        df.to_sql('servicenow_incidents', db_engine, if_exists='replace', index=False)
        print(f"Successfully loaded {len(df)} records into the 'servicenow_incidents' table.")
    except Exception as e:
        print(f"An error occurred during database load: {e}")

if __name__ == '__main__':
    try:
        sn_password = getpass.getpass(f"Enter ServiceNow password for user '{USERNAME}': ")
    except Exception as error:
        print('ERROR', error)
        exit()

    # Get the single database connection string from environment variables
    db_connection_string = os.getenv('DATABASE_URL')
    if not db_connection_string:
        print("Database connection string not found. Please set the DATABASE_URL environment variable.")
        exit()

    incidents_df = fetch_servicenow_incidents(INSTANCE_URL, USERNAME, sn_password)
    load_data_to_postgres(incidents_df, db_connection_string)