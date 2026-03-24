import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.volatility import (
    get_stock_data,
    compute_log_returns,
    compute_historical_volatility,
    compute_rolling_volatility,
    compute_ewma_volatility,
    get_fred_events,
    compute_event_impact
)

st.set_page_config(
    page_title="Volatility Estimator",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Volatility Estimator")
st.markdown("Compare different volatility measures on any stock")



st.sidebar.header("Settings")

ticker = st.sidebar.text_input("Stock Ticker", value="AAPL").upper()

start_date = st.sidebar.date_input("Start Date", value=pd.to_datetime("2020-01-01"))
end_date = st.sidebar.date_input("End Date", value=pd.to_datetime("2024-01-01"))

st.sidebar.markdown("---")
show_ewma = st.sidebar.checkbox("Show EWMA", value=True)
show_20d = st.sidebar.checkbox("Show 20 day", value=True)
show_60d = st.sidebar.checkbox("Show 60 day", value=True)
show_120d = st.sidebar.checkbox("Show 120 day", value=True)

with st.spinner("Loading data..."):
    df = get_stock_data(ticker, start_date, end_date)
    df = compute_log_returns(df)
    df = compute_rolling_volatility(df)
    df = compute_ewma_volatility(df)
    

hist_vol = compute_historical_volatility(df)

col1, col2, col3 = st.columns(3)

col1.metric("Ticker", ticker)
col2.metric("Historical Volatility", f"{hist_vol}%")
col3.metric("Data Points", len(df))   

st.subheader("Price History")

price_fig = go.Figure()

price_fig.add_trace(go.Scatter(
    x=df.index,
    y=df['Close'],
    name=ticker,
    line=dict(color='white', width=1.5),
    fill='tozeroy',
    fillcolor='rgba(255,255,255,0.05)'
))

price_fig.update_layout(
    xaxis_title="Date",
    yaxis_title="Price (USD)",
    hovermode="x unified",
    height=300
)

st.plotly_chart(price_fig, use_container_width=True)

st.markdown("---")
st.subheader("Volatility Over Time")    

fig = go.Figure()

if show_20d:
    fig.add_trace(go.Scatter(
        x=df.index, y=df['vol_20d'],
        name='20 day', line=dict(color='blue', width=1)
    ))

if show_60d:
    fig.add_trace(go.Scatter(
        x=df.index, y=df['vol_60d'],
        name='60 day', line=dict(color='green', width=1.5)
    ))

if show_120d:
    fig.add_trace(go.Scatter(
        x=df.index, y=df['vol_120d'],
        name='120 day', line=dict(color='red', width=2)
    ))

if show_ewma:
    fig.add_trace(go.Scatter(
        x=df.index, y=df['vol_ewma'],
        name='EWMA', line=dict(color='orange', width=2, dash='dash')
    ))

events = get_fred_events(start_date, end_date)
for event_name, event_date in events.items():
    fig.add_vline(
        x=pd.Timestamp(event_date).timestamp() * 1000,
        line_width=1,
        line_dash="dot",
        line_color="grey",
        annotation_text=event_name,
        annotation_position="top left",
        annotation_font_size=9,
    )
fig.update_layout(
    xaxis_title="Date",
    yaxis_title="Volatility (%)",
    hovermode="x unified",
    height=500
)

st.plotly_chart(fig, use_container_width=True)


st.markdown("---")
st.subheader("Event Impact Analysis")
st.markdown("Comparing realized volatility 5 days before vs after each macro event")

impact_df = compute_event_impact(df, events)

def color_change(val):
    if val > 0:
        return 'color: #ff4444'
    elif val < 0:
        return 'color: #44ff44'
    return ''

styled_df = impact_df.style.applymap(color_change, subset=['Change'])
st.dataframe(styled_df, use_container_width=True)