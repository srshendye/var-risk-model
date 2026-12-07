
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path


def plot_final_model_comparison(
    portfolio_returns,
    historical_results,
    parametric_results,
    monte_carlo_results,
    portfolio_value=1_000_000,
    save_dir=None
):
    """
    Generate final comparison visualizations for the
    Historical, Parametric, and Monte Carlo VaR models.

    Historical Simulation results are converted from
    return decimals to CAD for comparison.
    """

    # --------------------------------------------------
    # 1. Align all model results to common dates
    # --------------------------------------------------

    common = pd.concat(
        {
            "Historical": historical_results,
            "Parametric": parametric_results,
            "Monte Carlo": monte_carlo_results
        },
        axis=1,
        join="inner"
    )

    # Convert Historical Simulation results to CAD
    for metric in ["VaR_95", "ES_95", "VaR_99", "ES_99"]:
        common[("Historical", metric)] *= portfolio_value

    # Calculate actual portfolio losses in CAD
    actual_losses = (
        -portfolio_returns.reindex(common.index)
        * portfolio_value
    )

    # Create output directory if requested
    if save_dir is not None:
        save_dir = Path(save_dir)
        save_dir.mkdir(parents=True, exist_ok=True)

    models = ["Historical", "Parametric", "Monte Carlo"]

    # Plot styles
    styles = {
        "Historical": {
            "linestyle": "-",
            "linewidth": 1.2,
            "alpha": 0.85
        },
        "Parametric": {
            "linestyle": "--",
            "linewidth": 2,
            "alpha": 1
        },
        "Monte Carlo": {
            "linestyle": ":",
            "linewidth": 1.5,
            "alpha": 0.9
        }
    }

    # Plot Monte Carlo first so Parametric remains visible
    plot_order = ["Monte Carlo", "Historical", "Parametric"]

    # --------------------------------------------------
    # Stress period shading
    # --------------------------------------------------

    stress_periods = [
        ("2008-09-01", "2009-06-30", "2008 Financial Crisis"),
        ("2020-02-01", "2020-06-30", "COVID-19"),
        ("2022-01-01", "2022-12-31", "2022 Rate Hikes")
    ]

    def add_stress_periods(ax):
        for start, end, label in stress_periods:
            ax.axvspan(
                pd.Timestamp(start),
                pd.Timestamp(end),
                alpha=0.12,
                color="grey"
            )

    def finish_plot(fig, filename):
        fig.tight_layout()

        if save_dir is not None:
            fig.savefig(
                save_dir / filename,
                dpi=300,
                bbox_inches="tight"
            )

    # --------------------------------------------------
    # 2. Rolling VaR comparison
    # --------------------------------------------------

    fig, axes = plt.subplots(2, 1, figsize=(15, 10))

    for ax, confidence in zip(axes, [95, 99]):

        for model in plot_order:
            ax.plot(
                common.index,
                common[(model, f"VaR_{confidence}")],
                label=model,
                zorder=3 if model == "Parametric" else 2,
                **styles[model]
            )

        add_stress_periods(ax)

        ax.set_title(f"Rolling {confidence}% VaR")
        ax.set_ylabel("VaR (CAD)")
        ax.legend()
        ax.grid(alpha=0.3)

    axes[-1].set_xlabel("Date")

    finish_plot(fig, "rolling_var_comparison.png")

    # --------------------------------------------------
    # 3. Rolling Expected Shortfall comparison
    # --------------------------------------------------

    fig, axes = plt.subplots(2, 1, figsize=(15, 10))

    for ax, confidence in zip(axes, [95, 99]):

        for model in plot_order:
            ax.plot(
                common.index,
                common[(model, f"ES_{confidence}")],
                label=model,
                zorder=3 if model == "Parametric" else 2,
                **styles[model]
            )

        add_stress_periods(ax)

        ax.set_title(f"Rolling {confidence}% Expected Shortfall")
        ax.set_ylabel("Expected Shortfall (CAD)")
        ax.legend()
        ax.grid(alpha=0.3)

    axes[-1].set_xlabel("Date")

    finish_plot(fig, "rolling_es_comparison.png")

    # --------------------------------------------------
    # 4. Actual losses vs. VaR forecasts
    # --------------------------------------------------

    fig, axes = plt.subplots(3, 1, figsize=(15, 15))

    for ax, model in zip(axes, models):

        ax.plot(
            common.index,
            actual_losses,
            label="Actual Portfolio Loss",
            color="black",
            linewidth=0.7,
            alpha=0.6
        )

        for confidence in [95, 99]:
            ax.plot(
                common.index,
                common[(model, f"VaR_{confidence}")],
                label=f"{confidence}% VaR",
                linewidth=1
            )

            breaches = (
                actual_losses >
                common[(model, f"VaR_{confidence}")]
            )

            ax.scatter(
                common.index[breaches],
                actual_losses[breaches],
                s=12,
                label=f"{confidence}% Breach",
                alpha=0.7
            )

        add_stress_periods(ax)

        ax.set_title(f"{model}: Actual Losses vs. VaR")
        ax.set_ylabel("Loss (CAD)")
        ax.legend(ncol=2)
        ax.grid(alpha=0.3)

    axes[-1].set_xlabel("Date")

    finish_plot(fig, "actual_losses_vs_var.png")

    # --------------------------------------------------
    # 5. Observed vs. expected breach frequencies
    # --------------------------------------------------

    breach_data = []

    for model in models:
        for confidence in [95, 99]:

            var_column = (model, f"VaR_{confidence}")

            breaches = (
                actual_losses > common[var_column]
            )

            observed_rate = breaches.mean()
            expected_rate = 1 - confidence / 100

            breach_data.append({
                "Model": model,
                "Confidence": f"{confidence}%",
                "Observed": observed_rate,
                "Expected": expected_rate
            })

    breach_df = pd.DataFrame(breach_data)

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))

    for ax, confidence in zip(axes, ["95%", "99%"]):

        subset = breach_df[
            breach_df["Confidence"] == confidence
        ]

        x = range(len(subset))
        width = 0.35

        ax.bar(
            [i - width / 2 for i in x],
            subset["Observed"] * 100,
            width,
            label="Observed"
        )

        ax.bar(
            [i + width / 2 for i in x],
            subset["Expected"] * 100,
            width,
            label="Expected"
        )

        ax.set_xticks(list(x))
        ax.set_xticklabels(subset["Model"])
        ax.set_title(f"{confidence} VaR Breach Frequency")
        ax.set_ylabel("Breach Frequency (%)")
        ax.legend()
        ax.grid(axis="y", alpha=0.3)

    finish_plot(fig, "breach_frequency_comparison.png")

    # Display all comparison plots
    plt.show()

    return common, breach_df


# ==================================================
# Individual Rolling Historical Simulation Plots
# ==================================================

def plot_rolling_risk(rolling_results):

    fig, axes = plt.subplots(
        2,
        1,
        figsize=(14, 10),
        sharex=True
    )

    ax1 = axes[0]
    ax2 = axes[1]

    # --------------------------------------------------
    # Chart 1: Value at Risk
    # --------------------------------------------------

    ax1.plot(
        rolling_results.index,
        rolling_results["VaR_95"],
        label="95% VaR"
    )

    ax1.plot(
        rolling_results.index,
        rolling_results["VaR_99"],
        label="99% VaR"
    )

    ax1.axhline(
        rolling_results["VaR_95"].mean(),
        linestyle="--",
        alpha=0.7,
        label="Average 95% VaR"
    )

    ax1.axhline(
        rolling_results["VaR_99"].mean(),
        linestyle="--",
        alpha=0.7,
        label="Average 99% VaR"
    )

    ax1.set_title("Rolling Historical Simulation VaR")
    ax1.set_ylabel("Daily VaR (% of Portfolio Value)")

    ax1.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda y, _: f"{y:.1%}")
    )

    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # --------------------------------------------------
    # Chart 2: Expected Shortfall
    # --------------------------------------------------

    ax2.plot(
        rolling_results.index,
        rolling_results["ES_95"],
        label="95% ES"
    )

    ax2.plot(
        rolling_results.index,
        rolling_results["ES_99"],
        label="99% ES"
    )

    ax2.axhline(
        rolling_results["ES_95"].mean(),
        linestyle="--",
        alpha=0.7,
        label="Average 95% ES"
    )

    ax2.axhline(
        rolling_results["ES_99"].mean(),
        linestyle="--",
        alpha=0.7,
        label="Average 99% ES"
    )

    ax2.set_title(
        "Rolling Historical Simulation Expected Shortfall"
    )
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Daily ES (% of Portfolio Value)")

    ax2.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda y, _: f"{y:.1%}")
    )

    ax2.legend()
    ax2.grid(True, alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        "rolling_historical_risk.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()


def plot_rolling_var(rolling_results):

    fig, ax = plt.subplots(figsize=(14, 6))

    # Plot 95% VaR
    ax.plot(
        rolling_results.index,
        rolling_results["VaR_95"],
        label="95% VaR"
    )

    # Plot 99% VaR
    ax.plot(
        rolling_results.index,
        rolling_results["VaR_99"],
        label="99% VaR"
    )

    ax.set_title(
        "500-Day Rolling Historical Simulation VaR",
        fontsize=15,
        pad=15
    )

    ax.set_xlabel("Date", fontsize=11)
    ax.set_ylabel(
        "Daily VaR (% of Portfolio Value)",
        fontsize=11
    )

    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda y, _: f"{y:.1%}")
    )

    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        "rolling_historical_var.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()
