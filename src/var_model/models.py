import pandas as pd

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