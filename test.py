from utils.volatility import get_stock_data, compute_log_returns, compute_historical_volatility, compute_rolling_volatility, compute_ewma_volatility
df = get_stock_data("TSLA", "2023-01-01", "2024-01-01")
df = compute_log_returns(df)
vol = compute_historical_volatility(df)

df = compute_rolling_volatility(df)
print(df[['vol_20d', 'vol_60d', 'vol_120d']].tail(10))

print(f"Apple's historical volatility in 2023: {vol}%")

df = compute_ewma_volatility(df)
print(df[['vol_20d', 'vol_60d', 'vol_120d', 'vol_ewma']].tail(10))