### Initial Historical Simulation Results

The Historical Simulation model was initially estimated using 4,903 daily portfolio return observations spanning January 2007 onward. The portfolio consists of five ETFs with a total initial allocation of $1 million CAD.

| Metric | 95% Confidence | 99% Confidence |
|---|---:|---:|
| Daily VaR | 1.0869% | 1.9763% |
| Daily Expected Shortfall | 1.7201% | 2.9694% |
| VaR (CAD) | $10,869 | $19,763 |
| ES (CAD) | $17,201 | $29,694 |

The 99% VaR is higher than the 95% VaR, reflecting the more extreme loss threshold associated with a higher confidence level. Expected Shortfall exceeds VaR at both confidence levels, indicating that losses beyond the VaR threshold can be materially larger.

These full-history estimates provide an initial benchmark before implementing the 500-day rolling estimation window and conducting out-of-sample backtesting.



### Historical Simulation Model: Backtesting Results

The Historical Simulation model was evaluated using the Kupiec Proportion of Failures test across 4,405 daily observations.

At the 95% confidence level, the model recorded 218 VaR breaches, corresponding to an observed breach frequency of 4.95%, compared to the expected frequency of 5%. The Kupiec test produced a likelihood ratio statistic of 0.0243 and a p-value of 0.8762. Since the p-value exceeds the 5% significance threshold, the null hypothesis is not rejected. This suggests that the model's 95% VaR estimates are adequately calibrated in terms of unconditional breach frequency.

At the 99% confidence level, the model recorded 59 breaches, resulting in an observed frequency of 1.34%, compared to the expected frequency of 1%. The likelihood ratio statistic was 4.6323, with a p-value of 0.0314. Since the p-value is below the 5% significance threshold, the null hypothesis is rejected. This indicates that the model produces significantly more breaches than expected at the 99% confidence level, suggesting that it underestimates extreme portfolio risk.

Overall, the results indicate that Historical Simulation provides reasonable unconditional coverage at the 95% confidence level but exhibits limitations in estimating more extreme tail risk at the 99% level.


### Initial Parametric Model Results

The Parametric model assumes daily portfolio returns follow a normal distribution with a mean of zero and volatility estimated from historical returns. Full-history estimates use the available portfolio return sample, with a portfolio value of $1 million CAD.

| Metric | 95% Confidence | 99% Confidence |
|---|---:|---:|
| Daily VaR | 1.2359% | 1.7479% |
| Daily Expected Shortfall | 1.5498% | 2.0025% |
| VaR (CAD) | $12,359 | $17,479 |
| ES (CAD) | $15,498 | $20,025 |

The zero-mean assumption is used to avoid relying on an uncertain estimate of expected daily returns. Historical volatility is used to represent daily portfolio risk. The normal distribution provides a straightforward analytical approach, but may not fully capture extreme market movements or fat-tailed returns.

These full-history estimates provide an initial benchmark before applying the 500-day rolling estimation window and conducting out-of-sample backtesting.

### Parametric Model: Backtesting Results

The Parametric model was evaluated using the Kupiec Proportion of Failures test across 4,406 daily observations.

At the 95% confidence level, the model recorded 177 VaR breaches, corresponding to an observed breach frequency of 4.02%, compared to the expected frequency of 5%. The Kupiec test produced a likelihood ratio statistic of 9.5768 and a p-value of 0.0020. Since the p-value is below the 5% significance threshold, the null hypothesis is rejected. This indicates that the model records significantly fewer breaches than expected, suggesting its 95% VaR estimates are conservative in terms of unconditional breach frequency.

At the 99% confidence level, the model recorded 76 breaches, resulting in an observed frequency of 1.72%, compared to the expected frequency of 1%. The likelihood ratio statistic was 19.2220, with a p-value of 0.0000116. Since the p-value is below the 5% significance threshold, the null hypothesis is rejected. This indicates that the model produces significantly more breaches than expected at the 99% confidence level, suggesting that it underestimates the frequency of extreme portfolio losses.

Overall, the results indicate that the Parametric model does not achieve the expected unconditional coverage at either confidence level. It is relatively conservative at 95% but underestimates breach frequency at 99%.

### Initial Monte Carlo Simulation Results

The Monte Carlo model simulates 100,000 possible daily portfolio returns using a normal distribution with a zero expected return and historical portfolio volatility. The simulated returns are converted into CAD losses to estimate VaR and Expected Shortfall for the $1 million portfolio.

| Metric | 95% Confidence | 99% Confidence |
|---|---:|---:|
| Daily VaR | 1.2459% | 1.7606% |
| Daily Expected Shortfall | 1.5578% | 2.0191% |
| VaR (CAD) | $12,459 | $17,606 |
| ES (CAD) | $15,578 | $20,191 |

The Monte Carlo model uses the same distributional assumptions as the Parametric model. As a result, the estimates are expected to be similar, with small differences arising from simulation sampling. A fixed random seed is used to ensure reproducibility.

A rolling version was also implemented using a 500-day estimation window and 10,000 simulations per window. This allows risk estimates to adjust as historical portfolio volatility changes over time.

### Monte Carlo Model: Backtesting Results

The Monte Carlo model was evaluated using the Kupiec Proportion of Failures test across 4,407 daily observations.

At the 95% confidence level, the model recorded 178 VaR breaches, corresponding to an observed breach frequency of 4.04%, compared to the expected frequency of 5%. The Kupiec test produced a likelihood ratio statistic of 9.1446 and a p-value of 0.0025. Since the p-value is below the 5% significance threshold, the null hypothesis is rejected. This indicates that the model records fewer breaches than expected, suggesting its 95% VaR estimates are conservative in terms of unconditional breach frequency.

At the 99% confidence level, the model recorded 77 breaches, resulting in an observed frequency of 1.75%, compared to the expected frequency of 1%. The likelihood ratio statistic was 20.3252, with a p-value of 0.00000653. Since the p-value is below the 5% significance threshold, the null hypothesis is rejected. This indicates that the model produces more breaches than expected at the 99% confidence level, suggesting that it underestimates the frequency of extreme portfolio losses.

Overall, the Monte Carlo results are consistent with the Parametric model. Both approaches show fewer breaches than expected at 95% confidence and more breaches than expected at 99% confidence. Since both models currently use the same normal distribution and volatility assumptions, Monte Carlo primarily provides a simulation-based estimate rather than a fundamentally different risk model.

