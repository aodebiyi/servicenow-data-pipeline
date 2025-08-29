# dashboard.py
import streamlit as st
import pandas as pd
import os
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# --- Database Connection ---
def get_db_engine():
    """Establishes a SQLAlchemy engine connection to the PostgreSQL database."""
    try:
        db_user = os.getenv("DB_USER")
        db_password = os.getenv("DB_PASSWORD")
        if not db_user or not db_password:
            st.error("Database credentials (DB_USER, DB_PASSWORD) are not set as environment variables.")
            return None
            
        # SOLUTION: URL-encode the password to handle special characters
        encoded_password = quote_plus(db_password)
        db_connection_str = f'postgresql://{db_user}:{encoded_password}@localhost:5432/servicenow_db'
        engine = create_engine(db_connection_str)
        return engine
    except Exception as e:
        st.error(f"Failed to create database engine: {e}")
        return None

def load_data():
    """Loads incident data from the servicenow_incidents table using SQLAlchemy."""
    engine = get_db_engine()
    if engine is None:
        return pd.DataFrame()

    try:
        df = pd.read_sql('SELECT * FROM servicenow_incidents', engine)
        df['created_on'] = pd.to_datetime(df['created_on'])
        df['updated_on'] = pd.to_datetime(df['updated_on'])
        return df
    except Exception as e:
        st.error(f"Failed to execute SQL query: {e}")
        st.info("Please ensure you have run the main.py script to create and populate the 'servicenow_incidents' table.")
        return pd.DataFrame()

# --- Dashboard UI ---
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