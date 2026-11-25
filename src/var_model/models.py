import pandas as pd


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