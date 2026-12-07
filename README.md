# Portfolio Value-at-Risk Model

A Python project comparing three approaches to estimating one-day portfolio risk: Historical Simulation, Parametric (Variance-Covariance), and Monte Carlo simulation. The models estimate Value-at-Risk (VaR) and Expected Shortfall (ES) at the 95% and 99% confidence levels, with rolling estimates and backtesting.

## Portfolio

The analysis uses a hypothetical $1,000,000 CAD portfolio with the following ETF allocations:

| Asset | Weight |
|---|---:|
| XIU.TO | 25% |
| SPY | 25% |
| EFA | 15% |
| XBB.TO | 25% |
| GLD | 10% |

USD-denominated assets are converted to CAD using the USD/CAD exchange rate. Daily portfolio returns are calculated using fixed portfolio weights.

## Methodology

- **Historical Simulation:** Estimates VaR and ES directly from the empirical distribution of historical portfolio returns.
- **Parametric:** Assumes normally distributed daily portfolio returns, using historical volatility and a zero expected daily return.
- **Monte Carlo:** Simulates possible daily portfolio returns from a normal distribution using historical volatility, then estimates VaR and ES from simulated losses.

Each model also uses a 500-trading-day rolling estimation window. Rolling forecasts are aligned with the following day's realized portfolio return to support out-of-sample backtesting. The full-history Monte Carlo model uses 100,000 simulations; the rolling version uses 10,000 simulations per window.

The zero-mean assumption is a modelling choice for estimating short-horizon downside risk. It does not imply that the portfolio's actual expected return is zero. The current Monte Carlo implementation simulates portfolio-level returns rather than separately simulating each asset and their correlations.

## Full-History Model Results

Results below use the full available return sample and a portfolio value of $1 million CAD. Historical Simulation estimates are calculated as return percentages and converted to CAD for comparison.

| Model | Confidence | VaR | Expected Shortfall |
|---|---:|---:|---:|
| Historical Simulation | 95% | $10,857 (1.0857%) | $17,201 (1.7201%) |
| Historical Simulation | 99% | $19,750 (1.9750%) | $29,694 (2.9694%) |
| Parametric | 95% | $12,355 | $15,493 |
| Parametric | 99% | $17,473 | $20,018 |
| Monte Carlo | 95% | $12,456 | $15,574 |
| Monte Carlo | 99% | $17,602 | $20,186 |

The Parametric and Monte Carlo estimates are close because both currently use a normal distribution, zero expected return, and historical volatility. Small differences in Monte Carlo estimates result from simulation sampling. Historical Simulation produces a larger 99% Expected Shortfall, reflecting the more severe losses present in the empirical historical tail.

## Rolling Backtesting Results

Each model was evaluated over 4,410 rolling forecast observations using the Kupiec Proportion of Failures test. The test compares the observed frequency of VaR breaches with the expected frequency. A p-value below 0.05 indicates that the null hypothesis of correct unconditional coverage is rejected.

| Model | Confidence | Breaches | Observed Frequency | Expected Frequency | p-value | Result |
|---|---:|---:|---:|---:|---:|---|
| Historical Simulation | 95% | 218 | 4.94% | 5.00% | 0.8626 | Not rejected |
| Historical Simulation | 99% | 59 | 1.34% | 1.00% | 0.0320 | Rejected |
| Parametric | 95% | 177 | 4.01% | 5.00% | 0.0019 | Rejected |
| Parametric | 99% | 76 | 1.72% | 1.00% | 0.000012 | Rejected |
| Monte Carlo | 95% | 178 | 4.04% | 5.00% | 0.0024 | Rejected |
| Monte Carlo | 99% | 77 | 1.75% | 1.00% | 0.0000067 | Rejected |

Historical Simulation's 95% VaR is the only model-confidence combination for which the Kupiec test does not reject the expected breach frequency. At 99%, all three models record more breaches than expected, indicating that they underestimate the frequency of extreme losses. The Parametric and Monte Carlo models also record fewer breaches than expected at 95%, suggesting conservative coverage at that level, although the Kupiec test rejects the expected frequency.

The Kupiec test evaluates unconditional breach frequency. It does not test whether breaches cluster over time or assess the size of losses beyond VaR.

## Visualizations

The project generates rolling comparisons of VaR and Expected Shortfall across the three models, alongside actual portfolio losses and observed versus expected breach frequencies.

## Project Structure

```text
var-risk-model/
├── data/
├── src/
│   └── var_model/
│       ├── data.py
│       ├── models.py
│       ├── backtest.py
│       └── visualizations.py
├── tests/
├── requirements.txt
└── README.md
```

## Running the Project

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the analysis from the project root:

```bash
PYTHONPATH=src python -m var_model.data
```

## Limitations

The Parametric and current Monte Carlo models assume normally distributed portfolio returns, which may not adequately represent fat tails or extreme market movements. The Monte Carlo model operates at the portfolio level and does not yet model individual asset returns, correlations, or changing portfolio weights. Backtesting currently focuses on the Kupiec unconditional coverage test; additional tests could assess breach independence and clustering.

The project is intended as an educational exploration of market risk measurement and model comparison, rather than a production risk system.
