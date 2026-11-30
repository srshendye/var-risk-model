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