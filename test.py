import pandas as pd

prices = pd.read_csv(
    "data/raw_adjusted_prices.csv",
    index_col=0,
    parse_dates=True
)

print(prices[prices.isna().any(axis=1)].head(15))