"""
Streamlit dashboard for visualizing SmartCityVision people-count data.
"""

from __future__ import annotations

from datetime import datetime, time
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent / "people_count.csv"


@st.cache_data(ttl=60)
def load_people_counts(csv_path: Path = DATA_PATH) -> pd.DataFrame:
    """Load detections from CSV and ensure datetime types."""
    if not csv_path.exists():
        return pd.DataFrame(columns=["date", "people_count"])

    df = pd.read_csv(csv_path)
    if df.empty:
        return df

    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values("date").reset_index(drop=True)


def apply_date_filter(df: pd.DataFrame) -> pd.DataFrame:
    """Filter dataframe by date range selected in the sidebar."""
    if df.empty:
        return df

    min_date = df["date"].min().date()
    max_date = df["date"].max().date()
    default_range = (min_date, max_date)

    st.sidebar.header("Filters")
    start_date, end_date = st.sidebar.date_input(
        "Date range",
        default_range,
        min_value=min_date,
        max_value=max_date,
    )

    # Streamlit returns a single date if the range collapses
    if not isinstance(start_date, datetime):
        start_date = datetime.combine(start_date, time.min)
    if not isinstance(end_date, datetime):
        end_date = datetime.combine(end_date, time.max)

    mask = (df["date"] >= start_date) & (df["date"] <= end_date)
    return df.loc[mask].copy()


def render_stats(df: pd.DataFrame) -> None:
    """Display key KPIs."""
    if df.empty:
        st.warning("No detection data in the selected time range.")
        return

    latest_entry = df.iloc[-1]
    total_frames = len(df)
    total_people = int(df["people_count"].sum())
    avg_people = float(df["people_count"].mean())
    peak_people = int(df["people_count"].max())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Latest Count", int(latest_entry["people_count"]))
    col2.metric("Frames Analyzed", total_frames)
    col3.metric("Average People", f"{avg_people:.2f}")
    col4.metric("Peak People", peak_people)


def render_charts(df: pd.DataFrame) -> None:
    """Render time-series and aggregation charts."""
    if df.empty:
        return

    st.subheader("People Count Over Time")
    time_series = df.set_index("date")["people_count"]
    st.line_chart(time_series)

    st.subheader("Hourly Average Occupancy")
    hourly = (
        df.resample("H", on="date")["people_count"]
        .mean()
        .dropna()
        .reset_index()
    )
    if hourly.empty:
        st.info("Insufficient data for hourly aggregation.")
    else:
        hourly = hourly.set_index("date")
        st.bar_chart(hourly["people_count"])


def render_table(df: pd.DataFrame) -> None:
    """Show raw data table."""
    if df.empty:
        return

    st.subheader("Raw Detection Records")
    st.dataframe(
        df.rename(columns={"date": "Timestamp", "people_count": "People Count"}),
        use_container_width=True,
        height=400,
    )


def main() -> None:
    st.set_page_config(
        page_title="SmartCityVision Dashboard",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("SmartCityVision Occupancy Dashboard")
    st.caption(
        "Live statistics powered by `people_count.csv`. "
        "Refresh the page to fetch the latest detections."
    )

    data = load_people_counts()
    filtered = apply_date_filter(data)

    render_stats(filtered)
    render_charts(filtered)
    render_table(filtered)


if __name__ == "__main__":
    main()

