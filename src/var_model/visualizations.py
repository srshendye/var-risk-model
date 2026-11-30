import matplotlib.pyplot as plt

def plot_rolling_risk(rolling_results):

    # Create a figure with two vertically stacked charts
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(14, 10),
        sharex=True
    )

    # Assign each subplot to a variable
    ax1 = axes[0]
    ax2 = axes[1]

    # -------------------------
    # Chart 1: Value at Risk
    # -------------------------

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

    # -------------------------
    # Chart 2: Expected Shortfall
    # -------------------------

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

    ax2.set_title("Rolling Historical Simulation Expected Shortfall")
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Daily ES (% of Portfolio Value)")

    ax2.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda y, _: f"{y:.1%}")
    )

    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # Improve spacing between the charts
    fig.tight_layout()

    # Save the figure
    fig.savefig(
        "rolling_historical_risk.png",
        dpi=300,
        bbox_inches="tight"
    )

    # Display the figure
    plt.show()


def plot_rolling_var(rolling_results):

    # Create the figure and axes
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
    ax.set_ylabel("Daily VaR (% of Portfolio Value)", fontsize=11)

    # Display percentages on the y-axis
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda y, _: f"{y:.1%}")
    )

    # Add legend and grid
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Adjust layout and display
    fig.tight_layout()

    fig.savefig(
    "rolling_historical_var.png",
    dpi=300,
    bbox_inches="tight"
)
    plt.show()