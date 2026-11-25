from pathlib import Path

import pandas as pd
import yfinance as yf

# Project configuration
START_DATE = "2007-01-01"

ASSET_TICKERS = [
    "XIU.TO",
    "SPY",
    "EFA",
    "XBB.TO",
    "GLD",
]

FX_TICKER = "USDCAD=X"

ALL_TICKERS = ASSET_TICKERS + [FX_TICKER]

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"



def download_adjusted_prices(start_date=START_DATE):
    """
    Download daily adjusted closing prices for all portfolio
    holdings and the USD/CAD exchange rate.

    Returns:
        DataFrame containing daily adjusted closing prices.
    """

    downloaded_prices = []

    for ticker in ALL_TICKERS:

        print(f"Downloading {ticker}...")

        history = yf.Ticker(ticker).history(
            start=start_date,
            auto_adjust=True
        )

        if history.empty:
            raise ValueError(f"No historical data found for {ticker}")

        print(history)

        # Keep adjusted closing prices
        close_prices = history["Close"].rename(ticker)

        # Remove timezone information for consistent date alignment
        close_prices.index = close_prices.index.tz_localize(None)

        print(
            f"  First observation: {close_prices.first_valid_index()}"
        )

        downloaded_prices.append(close_prices)



    #Combine all individual price series
    prices = pd.concat(downloaded_prices, axis=1, sort=False)

    # Sort observations chronologically
    prices = prices.sort_index()

    # Create data directory if it doesn't exist
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Cache downloaded data locally
    prices.to_csv(DATA_DIR / "raw_adjusted_prices.csv")

    print("\nDownload complete.")
    print(f"Dataset shape: {prices.shape}")

    return prices

def prepare_prices(prices):
    """
    Convert USD-denominated ETF prices to CAD
    and align all assets by trading date.
    """

    prices = prices.copy().sort_index()

    # Forward-fill missing exchange rates
    fx = prices[FX_TICKER].ffill()

    # Convert USD-denominated ETFs into CAD
    usd_assets = ["SPY", "EFA", "GLD"]

    for ticker in usd_assets:
        prices[ticker] = prices[ticker] * fx

    # Keep only our five portfolio assets
    prices = prices[ASSET_TICKERS]

    # Keep dates where all five ETFs have valid prices
    prices = prices.dropna(how="any")

    return prices

def calculate_returns(prices):
    """
    Calculate daily simple returns for each asset.
    """

    returns = prices.pct_change(fill_method=None)

    # Remove first row because it has no previous price
    returns = returns.dropna()

    return returns

def calculate_portfolio_returns(returns):
    """
    Calculate daily portfolio returns using fixed portfolio weights.
    """

    weights = {
        "XIU.TO": 0.25,
        "SPY": 0.25,
        "EFA": 0.15,
        "XBB.TO": 0.25,
        "GLD": 0.10
    }

    portfolio_returns = returns.mul(weights).sum(axis=1)

    return portfolio_returns




if __name__ == "__main__":

    # Download raw market prices
    prices = download_adjusted_prices()

    # Prepare CAD-denominated prices
    cad_prices = prepare_prices(prices)

    # Inspect results
    print("\nPrepared CAD prices:")
    print(cad_prices.head())

    print("\nDataset shape:")
    print(cad_prices.shape)

    print("\nMissing values:")
    print(cad_prices.isna().sum())

    # Save processed data
    cad_prices.to_csv(DATA_DIR / "processed_cad_prices.csv")

    # Calculate daily asset returns
    returns = calculate_returns(cad_prices)

    print("\nDaily asset returns:")
    print(returns.head())

    print("\nReturn dataset shape:")
    print(returns.shape)

    returns.to_csv(DATA_DIR / "daily_asset_returns.csv")

        # Calculate daily portfolio returns
    portfolio_returns = calculate_portfolio_returns(returns)

    print("\nDaily portfolio returns:")
    print(portfolio_returns.head())

    print("\nPortfolio return summary:")
    print(portfolio_returns.describe())

    portfolio_returns.to_csv(DATA_DIR / "daily_portfolio_returns.csv")

    from var_model.models import historical_var_es

# Calculate 95% and 99% Historical VaR
for confidence in [0.95, 0.99]:

    results = historical_var_es(
        portfolio_returns,
        confidence
    )

    print(f"\nHistorical Simulation ({confidence:.0%})")
    print(f"VaR: {results['VaR']:.4%}")
    print(f"Expected Shortfall: {results['Expected Shortfall']:.4%}")