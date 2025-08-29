import pandas as pd
import getpass
import os
from pysnc import ServiceNowClient
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# --- Configuration ---
INSTANCE_URL = 'https://dev201173.service-now.com' 
USERNAME = 'admin'

def fetch_servicenow_incidents(instance, user, password):
    """Connects to ServiceNow and fetches active incident records."""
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
                # SOLUTION: Use get_display_value() for datetimes to ensure a clean, consistent string format.
                'created_on': r.get_display_value('sys_created_on'),
                'updated_on': r.get_display_value('sys_updated_on')
            }
            incidents_list.append(incident_data)
            
        print(f"Successfully fetched {len(incidents_list)} active incident records.")
        return pd.DataFrame(incidents_list)

    except Exception as e:
        print(f"An error occurred during data extraction: {e}")
        return None

def load_data_to_postgres(df, db_user, db_password):
    """Loads a pandas DataFrame into the PostgreSQL database."""
    if df is None or df.empty:
        print("No data to load. Skipping database insertion.")
        return

    print("Connecting to PostgreSQL to load data...")
    try:
        encoded_password = quote_plus(db_password)
        db_connection_str = f'postgresql://{db_user}:{encoded_password}@localhost:5432/servicenow_db'
        db_engine = create_engine(db_connection_str)
        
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

    db_user = os.getenv('DB_USER')
    db_password = os.getenv('DB_PASSWORD')

    if not db_user or not db_password:
        print("Database credentials not found. Please set DB_USER and DB_PASSWORD environment variables.")
        exit()

    incidents_df = fetch_servicenow_incidents(INSTANCE_URL, USERNAME, sn_password)
    
    load_data_to_postgres(incidents_df, db_user, db_password)