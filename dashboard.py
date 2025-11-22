import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import os

# Set page config
st.set_page_config(
    page_title="People Counting Dashboard",
    layout="wide",
    page_icon="👥"
)

# Title
st.title("👥 People Counting Dashboard")

# Load data
@st.cache_data
def load_data(csv_file="people_count.csv"):
    if not os.path.exists(csv_file):
        st.warning(f"CSV file '{csv_file}' not found. Please run the tracking script first.")
        return None
    
    try:
        df = pd.read_csv(csv_file)
        # Convert date column to datetime and rename for compatibility
        df['date'] = pd.to_datetime(df['date'])
        df = df.rename(columns={'date': 'timestamp', 'people_count': 'person'})
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.write("CSV content preview:")
        try:
            with open(csv_file, 'r') as f:
                st.text(f.read(500))  # Show first 500 chars of the file
        except Exception as e2:
            st.error(f"Could not read file: {e2}")
        return None

# Load the data
df = load_data()

if df is not None and not df.empty:
    # Sidebar for filters
    st.sidebar.header("Filters")
    
    # Date range selector
    min_date = df['timestamp'].min().date()
    max_date = df['timestamp'].max().date()
    date_range = st.sidebar.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df = df[(df['timestamp'].dt.date >= start_date) & 
                         (df['timestamp'].dt.date <= end_date)]
    else:
        filtered_df = df
    
    # Time aggregation
    time_agg = st.sidebar.selectbox(
        "Time aggregation",
        ["Raw", "Hourly", "Daily"]
    )
    
    if time_agg == "Hourly":
        filtered_df = filtered_df.set_index('timestamp').resample('H').sum().reset_index()
    elif time_agg == "Daily":
        filtered_df = filtered_df.set_index('timestamp').resample('D').sum().reset_index()
    
    # Main metrics
    st.subheader("Summary")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total People", int(filtered_df['person'].sum()) if 'person' in filtered_df else 0)
    
    with col2:
        st.metric("Total Cars", int(filtered_df['car'].sum()) if 'car' in filtered_df else 0)
    
    with col3:
        st.metric("Total Buses", int(filtered_df['bus'].sum()) if 'bus' in filtered_df else 0)
    
    # Time series chart
    st.subheader("People Count Over Time")
    fig = px.line(
        filtered_df,
        x='timestamp',
        y='person',
        labels={'timestamp': 'Time', 'person': 'People Count'},
        title='People Count Over Time'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Object type distribution
    st.subheader("Object Distribution")
    object_cols = [col for col in filtered_df.columns if col not in ['timestamp', 'total_objects']]
    object_counts = filtered_df[object_cols].sum().sort_values(ascending=False)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig = px.bar(
            x=object_counts.index,
            y=object_counts.values,
            labels={'x': 'Object Type', 'y': 'Count'},
            title='Total Object Counts'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.dataframe(
            object_counts.reset_index().rename(columns={'index': 'Object', 0: 'Count'}),
            use_container_width=True,
            hide_index=True
        )
    
    # Raw data
    st.subheader("Raw Data")
    st.dataframe(filtered_df, use_container_width=True)
    
    # Download button
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download data as CSV",
        data=csv,
        file_name=f"people_count_filtered_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime='text/csv',
    )
else:
    st.warning("No data available. Please run the tracking script first to collect data.")
