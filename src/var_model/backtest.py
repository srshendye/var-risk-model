
import pandas as pd
import math
from scipy.stats import chi2


def backtest_var(portfolio_returns, rolling_results):
    """
    Compare historical VaR forecasts against actual portfolio returns.

    A breach occurs when the actual portfolio loss exceeds
    the predicted VaR threshold.
    """

    # Combine actual returns with their corresponding VaR forecasts
    backtest = rolling_results.join(
        portfolio_returns.rename("Actual_Return"),
        how="inner"
    )

    # Convert returns into positive losses
    backtest["Actual_Loss"] = -backtest["Actual_Return"]

    # Identify 95% VaR breaches
    backtest["Breach_95"] = (
        backtest["Actual_Loss"] > backtest["VaR_95"]
    )

    # Identify 99% VaR breaches
    backtest["Breach_99"] = (
        backtest["Actual_Loss"] > backtest["VaR_99"]
    )

    return backtest


def kupiec_test(backtest_results, confidence_level, breach_column):
    """
    Perform the Kupiec Proportion of Failures test.

    Tests whether the observed VaR breach frequency
    is consistent with the expected breach probability.
    """

    # Total number of observations
    n = len(backtest_results)

    # Number of observed breaches
    x = backtest_results[breach_column].sum()

    # Expected breach probability
    p = 1 - confidence_level

    # Observed breach probability
    p_hat = x / n

    # Log-likelihood under the null hypothesis
    log_likelihood_null = (
        (n - x) * math.log(1 - p)
        + x * math.log(p)
    )

    # Log-likelihood under the alternative hypothesis
    if x == 0:
        log_likelihood_alternative = (
            n * math.log(1 - p_hat)
        )

    elif x == n:
        log_likelihood_alternative = (
            n * math.log(p_hat)
        )

    else:
        log_likelihood_alternative = (
            (n - x) * math.log(1 - p_hat)
            + x * math.log(p_hat)
        )

    # Calculate likelihood ratio statistic
    lr_statistic = 2 * (
        log_likelihood_alternative - log_likelihood_null
    )

    # Calculate p-value using chi-squared distribution
    p_value = chi2.sf(lr_statistic, df=1)

    return {
        "Confidence Level": confidence_level,
        "Observations": n,
        "Breaches": x,
        "Expected Breach Rate": p,
        "Observed Breach Rate": p_hat,
        "LR Statistic": lr_statistic,
        "P-Value": p_value,
        "Reject Null": p_value < 0.05
    }
