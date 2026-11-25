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