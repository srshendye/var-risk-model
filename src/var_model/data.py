from pathlib import Path

import pandas as pd
import yfinance as yf
from var_model.models import rolling_historical_var_es, rolling_parametric_var_es, monte_carlo_var_es,historical_var_es, parametric_var_es, rolling_monte_carlo_var_es
from var_model.visualizations import plot_final_model_comparison
from var_model.backtest import backtest_var, kupiec_test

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



# Calculate 95% and 99% Historical VaR
for confidence in [0.95, 0.99]:

    results = historical_var_es(
        portfolio_returns,
        confidence
    )

    print(f"\nHistorical Simulation ({confidence:.0%})")
    print(f"VaR: {results['VaR']:.4%}")
    print(f"Expected Shortfall: {results['Expected Shortfall']:.4%}")


print("Portfolio return count:", len(portfolio_returns))
print("Rolling window:", 500)

# Calculate rolling Historical Simulation VaR and ES
rolling_results = rolling_historical_var_es(
    portfolio_returns,
    window=500
)

print("\nRolling Historical Simulation Results:")
print(rolling_results.head())

print("\nRolling results shape:")
print(rolling_results.shape)

print("\nSummary statistics:")
print(rolling_results.describe())

# Save results
rolling_results.to_csv(DATA_DIR / "rolling_historical_var.csv")


# Backtest rolling VaR forecasts
backtest_results = backtest_var(
    portfolio_returns,
    rolling_results
)

# Run Kupiec Proportion of Failures test

kupiec_95 = kupiec_test(
    backtest_results,
    confidence_level=0.95,
    breach_column="Breach_95"
)

kupiec_99 = kupiec_test(
    backtest_results,
    confidence_level=0.99,
    breach_column="Breach_99"
)

print("\nKupiec Test Results:")
print("\n95% VaR:")
print(kupiec_95)

print("\n99% VaR:")
print(kupiec_99)

print("\nBacktesting Results:")
print(backtest_results.head())

print("\nTotal observations:")
print(len(backtest_results))

print("\n95% VaR breaches:")
print(backtest_results["Breach_95"].sum())

print("\n99% VaR breaches:")
print(backtest_results["Breach_99"].sum())

# Calculate breach frequencies
print("\n95% VaR breach frequency:")
print(f"{backtest_results['Breach_95'].mean():.2%}")

print("\n99% VaR breach frequency:")
print(f"{backtest_results['Breach_99'].mean():.2%}")

# Save results
backtest_results.to_csv(
    DATA_DIR / "backtest_results.csv"
)

# Parametric VaR and ES

parametric_95 = parametric_var_es(
    portfolio_returns,
    confidence_level=0.95
)

parametric_99 = parametric_var_es(
    portfolio_returns,
    confidence_level=0.99
)

print("\nParametric VaR Results:")

print("\n95% Confidence Level:")
print(parametric_95)

print("\n99% Confidence Level:")
print(parametric_99)

# Calculate rolling Parametric VaR and ES

parametric_rolling_results = rolling_parametric_var_es(
    portfolio_returns,
    window=500
)

print("\nRolling Parametric VaR Summary:")
print(parametric_rolling_results.describe())

parametric_rolling_results.to_csv(
    DATA_DIR / "rolling_parametric_var.csv"
)

# Backtest Parametric VaR

parametric_backtest_results = backtest_var(
    portfolio_returns,
    parametric_rolling_results, 
    portfolio_value=1_000_000
)

# Run Kupiec tests

parametric_kupiec_95 = kupiec_test(
    parametric_backtest_results,
    confidence_level=0.95,
    breach_column="Breach_95"
)

parametric_kupiec_99 = kupiec_test(
    parametric_backtest_results,
    confidence_level=0.99,
    breach_column="Breach_99"
)

print("\nParametric Kupiec Test Results:")

print("\n95% VaR:")
print(parametric_kupiec_95)

print("\n99% VaR:")
print(parametric_kupiec_99)


# Monte Carlo VaR and ES
print("\nMonte Carlo VaR and ES:")

for confidence_level in [0.95, 0.99]:
    results = monte_carlo_var_es(
        portfolio_returns,
        confidence_level
    )

    print(f"\nConfidence Level: {confidence_level:.0%}")
    print(f"VaR: ${results['VaR']:,.2f}")
    print(f"Expected Shortfall: ${results['Expected Shortfall']:,.2f}")

# Rolling Monte Carlo VaR and ES
monte_carlo_rolling_results = rolling_monte_carlo_var_es(
    portfolio_returns,
    window=500,
    simulations=10_000
)

print("\nRolling Monte Carlo VaR and ES:")
print(monte_carlo_rolling_results.describe())

monte_carlo_rolling_results.to_csv(
    DATA_DIR / "rolling_monte_carlo_var.csv"
)

# Monte Carlo backtesting
monte_carlo_backtest_results = backtest_var(
    portfolio_returns,
    monte_carlo_rolling_results,
    portfolio_value=1_000_000
)

print("\nMonte Carlo Backtesting:")
print(
    "95% VaR breaches:",
    monte_carlo_backtest_results["Breach_95"].sum()
)
print(
    "99% VaR breaches:",
    monte_carlo_backtest_results["Breach_99"].sum()
)

# Kupiec tests
monte_carlo_kupiec_95 = kupiec_test(
    monte_carlo_backtest_results,
    0.95,
    "Breach_95"
)

monte_carlo_kupiec_99 = kupiec_test(
    monte_carlo_backtest_results,
    0.99,
    "Breach_99"
)

print("\nMonte Carlo Kupiec Test:")
print(monte_carlo_kupiec_95)
print(monte_carlo_kupiec_99)

# Final model comparison visualizations

comparison_results, breach_comparison = plot_final_model_comparison(
    portfolio_returns=portfolio_returns,
    historical_results=rolling_results,
    parametric_results=parametric_rolling_results,
    monte_carlo_results=monte_carlo_rolling_results,
    portfolio_value=1_000_000,
    save_dir=DATA_DIR / "visualizations"
)

print("\nBreach Frequency Comparison:")
print(breach_comparison)