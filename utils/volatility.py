import numpy as np
import pandas as pd
import yfinance as yf
import os
from dotenv import load_dotenv
from fredapi import Fred

def get_stock_data(ticker, start, end):
    df = yf.download(ticker, start=start, end=end)
    df = df[['Close']].dropna()
    df.index = pd.to_datetime(df.index)
    df.columns = df.columns.droplevel(1)
    return df

def compute_log_returns(df):
    df = df.copy()
    df['log_return'] = np.log(df['Close'] / df['Close'].shift(1))
    df = df.dropna()
    return df

def compute_historical_volatility(df):
    annual_vol = df['log_return'].std() * np.sqrt(252)
    return round(annual_vol * 100, 2)

def compute_rolling_volatility(df, windows=[20, 60, 120]):
    df = df.copy()
    for window in windows:
        df[f'vol_{window}d'] = (
            df['log_return']
            .rolling(window)
            .std()
            * np.sqrt(252)
            * 100
        )
    return df

def compute_ewma_volatility(df, lambda_=0.94):
    df = df.copy()
    returns_sq = df['log_return'] ** 2
    ewma_var = returns_sq.ewm(alpha=1 - lambda_, adjust=False).mean()
    df['vol_ewma'] = np.sqrt(ewma_var) * np.sqrt(252) * 100
    return df


def get_macro_events():
    events = {
        "Trump Tariffs Announced": "2025-04-02",
        "Fed Meeting (Mar)": "2025-03-19",
        "Fed Meeting (May)": "2025-05-07",
        "Fed Meeting (Jun)": "2025-06-18",
        "CPI Release (Mar)": "2025-03-12",
        "CPI Release (Apr)": "2025-04-10",
        "CPI Release (May)": "2025-05-13",
    }
    return events
def compute_event_impact(df, events):
    results = []
    for event_name, event_date in events.items():
        event_ts = pd.Timestamp(event_date)
        
        pre_window = df[df.index < event_ts].tail(5)
        post_window = df[df.index >= event_ts].head(5)
        
        if len(pre_window) < 3 or len(post_window) < 3:
            continue
            
        pre_vol = pre_window['log_return'].std() * np.sqrt(252) * 100
        post_vol = post_window['log_return'].std() * np.sqrt(252) * 100
        change = post_vol - pre_vol
        
        results.append({
            'Event': event_name,
            'Date': event_date,
            'Pre Vol (5d)': round(pre_vol, 2),
            'Post Vol (5d)': round(post_vol, 2),
            'Change': round(change, 2)
        })
    
    return pd.DataFrame(results)



def get_fred_events(start, end):
    import pandas as pd
    events = {}
    
    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end)
    
    # CPI is released on the second or third Wednesday of every month
    date = start_ts
    while date <= end_ts:
        # find second wednesday of the month
        first_day = date.replace(day=1)
        first_wednesday = first_day + pd.offsets.Week(weekday=2)
        if first_wednesday.month != first_day.month:
            first_wednesday += pd.offsets.Week(1)
        cpi_date = first_wednesday + pd.offsets.Week(1)
        
        if start_ts <= cpi_date <= end_ts:
            label = f"CPI Release ({cpi_date.strftime('%b %Y')})"
            events[label] = cpi_date.strftime('%Y-%m-%d')
        
        # move to next month
        date = (date.replace(day=1) + pd.DateOffset(months=1))
    
    # Fed meets 8 times a year, roughly every 6-7 weeks
    # These are the actual scheduled meeting end dates
    fed_dates = [
        "2020-01-29", "2020-03-15", "2020-04-29", "2020-06-10",
        "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
        "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16",
        "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
        "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15",
        "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
        "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14",
        "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
        "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12",
        "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
        "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
        "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    ]
    
    for date_str in fed_dates:
        fed_ts = pd.Timestamp(date_str)
        if start_ts <= fed_ts <= end_ts:
            label = f"Fed Meeting ({fed_ts.strftime('%b %Y')})"
            events[label] = date_str
    
    return events