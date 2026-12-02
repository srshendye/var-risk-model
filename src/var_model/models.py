import pandas as pd
from scipy.stats import norm 
import numpy as np



def rolling_monte_carlo_var_es(
    portfolio_returns,
    window=500,
    simulations=10_000,
    portfolio_value=1_000_000,
    seed=42
):
    """
    Calculate rolling Monte Carlo VaR and Expected Shortfall
    using a historical volatility estimation window.
    """

    results = []

    # Create a random number generator
    rng = np.random.default_rng(seed)

    # Start once we have enough historical observations
    for i in range(window, len(portfolio_returns)):

        # Select the previous 500 daily returns
        historical_window = portfolio_returns.iloc[i-window:i]

        # Estimate volatility from the historical window
        sigma = historical_window.std()

        # Assume zero expected return
        mu = 0

        # Generate simulated daily portfolio returns
        simulated_returns = rng.normal(
            loc=mu,
            scale=sigma,
            size=simulations
        )

        # Convert returns into dollar losses
        simulated_losses = -simulated_returns * portfolio_value

        # Calculate 95% and 99% VaR
        var_95 = np.quantile(simulated_losses, 0.95)
        var_99 = np.quantile(simulated_losses, 0.99)

        # Calculate Expected Shortfall
        es_95 = simulated_losses[
            simulated_losses >= var_95
        ].mean()

        es_99 = simulated_losses[
            simulated_losses >= var_99
        ].mean()

        results.append({
            "Date": portfolio_returns.index[i],
            "VaR_95": var_95,
            "ES_95": es_95,
            "VaR_99": var_99,
            "ES_99": es_99
        })

    return pd.DataFrame(results).set_index("Date")

def monte_carlo_var_es(
    portfolio_returns,
    confidence_level,
    simulations=100_000,
    portfolio_value=1_000_000,
    seed=42
):
    """
    Calculate Monte Carlo VaR and Expected Shortfall
    using simulated normally distributed portfolio returns.
    """

    # Estimate historical daily volatility
    sigma = portfolio_returns.std()

    # Assume zero expected daily return
    mu = 0

    # Create a random number generator
    rng = np.random.default_rng(seed)

    # Generate simulated daily portfolio returns
    simulated_returns = rng.normal(
        loc=mu,
        scale=sigma,
        size=simulations
    )

    # Convert simulated returns into dollar losses
    simulated_losses = -simulated_returns * portfolio_value

    # Calculate VaR at the selected confidence level
    var = np.quantile(simulated_losses, confidence_level)

    # Calculate Expected Shortfall
    tail_losses = simulated_losses[simulated_losses >= var]
    expected_shortfall = tail_losses.mean()

    return {
        "VaR": var,
        "Expected Shortfall": expected_shortfall
    }


def parametric_var_es(portfolio_returns, confidence_level, portfolio_value=1_000_000):
    """
    Calculate Parametric VaR and Expected Shortfall
    assuming normally distributed portfolio returns
    and a zero expected return.
    """

    # Calculate daily portfolio volatility
    sigma = portfolio_returns.std()

    # Calculate the standard normal critical value
    z = norm.ppf(confidence_level)

    # Assume zero expected return
    mu = 0

    # Calculate VaR
    var = portfolio_value * (z * sigma - mu)

    # Calculate Expected Shortfall
    es = portfolio_value * (
        (sigma * norm.pdf(z) / (1 - confidence_level)) - mu
    )

    return {
        "VaR": var,
        "Expected Shortfall": es
    }

def rolling_historical_var_es(portfolio_returns, window=500):

    results = []

    # Start once we have enough historical observations
    for i in range(window, len(portfolio_returns)):

        # Select the previous 500 daily returns
        historical_window = portfolio_returns.iloc[i-window:i]

        # Calculate 95% and 99% VaR and ES
        var_95 = historical_var_es(historical_window, 0.95)
        var_99 = historical_var_es(historical_window, 0.99)

        # Store the estimates alongside the forecast date
        results.append({
            "Date": portfolio_returns.index[i],
            "VaR_95": var_95["VaR"],
            "ES_95": var_95["Expected Shortfall"],
            "VaR_99": var_99["VaR"],
            "ES_99": var_99["Expected Shortfall"]
        })

    return pd.DataFrame(results).set_index("Date")

def rolling_parametric_var_es(portfolio_returns, window=500):
    """
    Calculate rolling Parametric VaR and Expected Shortfall
    using a 500-day historical window.
    """

    results = []

    # Start once we have enough historical observations
    for i in range(window, len(portfolio_returns)):

        # Select the previous 500 daily returns
        historical_window = portfolio_returns.iloc[i-window:i]

        # Calculate 95% and 99% Parametric VaR and ES
        var_95 = parametric_var_es(historical_window, 0.95)
        var_99 = parametric_var_es(historical_window, 0.99)

        results.append({
            "Date": portfolio_returns.index[i],
            "VaR_95": var_95["VaR"],
            "ES_95": var_95["Expected Shortfall"],
            "VaR_99": var_99["VaR"],
            "ES_99": var_99["Expected Shortfall"]
        })

    return pd.DataFrame(results).set_index("Date")


def historical_var_es(portfolio_returns, confidence_level):
    """
    Calculate Historical Simulation VaR and Expected Shortfall.

    Parameters:
        portfolio_returns: Historical daily portfolio returns
        confidence_level: Confidence level (e.g. 0.95 or 0.99)

    Returns:
        Dictionary containing VaR and Expected Shortfall
    """

    # Find the return percentile corresponding to the loss threshold - flip of the CI because speaking in terms of loss
    return_quantile = portfolio_returns.quantile(1 - confidence_level)

    # Convert negative returns into positive loss values 
    var = -return_quantile
    #VARX = can say with X% certainty that the daily loss wont exceed VARX% - can convert to a dolllar value using portfolio value

    # Identify returns that fall beyond the VaR threshold
    tail_returns = portfolio_returns[portfolio_returns <= return_quantile]

    # Calculate the average loss in the tail
    expected_shortfall = -tail_returns.mean()
    #ES = the average loss in the cases where the loss exceeds the VaR

    return {
        "VaR": var,
        "Expected Shortfall": expected_shortfall
    }