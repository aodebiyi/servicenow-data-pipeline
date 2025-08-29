# dashboard.py
import streamlit as st
import pandas as pd
import os
from sqlalchemy import create_engine

# --- Database Connection ---
def get_db_engine():
    """
    Establishes a SQLAlchemy engine connection.
    It intelligently reads credentials from Streamlit Secrets when deployed
    and from local environment variables when run locally.
    """
    try:
        db_connection_string = None
        # Check if running in Streamlit Cloud (where st.secrets is available)
        if hasattr(st, 'secrets'):
            db_connection_string = st.secrets.get("DATABASE_URL")
        # Otherwise, fall back to local environment variables
        else:
            db_connection_string = os.getenv("DATABASE_URL")

        if not db_connection_string:
            # This is the error message you are seeing.
            st.error("Database connection string is not set. Please set the DATABASE_URL environment variable in your terminal.")
            return None
            
        engine = create_engine(db_connection_string)
        return engine
    except Exception as e:
        st.error(f"Failed to create database engine. Error: {e}")
        return None

def load_data():
    """Loads incident data from the servicenow_incidents table."""
    engine = get_db_engine()
    if engine is None:
        return pd.DataFrame()

    try:
        df = pd.read_sql('SELECT * FROM servicenow_incidents', engine)
        # Ensure date columns are parsed correctly, coercing errors
        df['created_on'] = pd.to_datetime(df['created_on'], errors='coerce')
        df['updated_on'] = pd.to_datetime(df['updated_on'], errors='coerce')
        return df
    except Exception as e:
        st.error(f"Failed to execute SQL query: {e}")
        st.info("Please ensure the 'servicenow_incidents' table exists and has been populated by running the main.py script.")
        return pd.DataFrame()

# --- Dashboard UI (remains the same) ---
st.set_page_config(layout="wide")
st.title('ServiceNow Incident Analysis Dashboard')

df = load_data()

if not df.empty:
    st.header('Active Incident Overview')
    st.dataframe(df)

    col1, col2 = st.columns(2)

    with col1:
        st.header('Incidents by State')
        state_counts = df['state'].value_counts()
        st.bar_chart(state_counts)

        st.header('Incidents by Category')
        category_counts = df['category'].value_counts()
        st.bar_chart(category_counts)

    with col2:
        st.header('Incidents by Priority')
        priority_counts = df['priority'].value_counts()
        st.bar_chart(priority_counts)

        st.header('Top 5 Incident Callers')
        top_callers = df['caller'].value_counts().nlargest(5)
        st.bar_chart(top_callers)
else:
    st.warning("No data loaded. Cannot display dashboard.")