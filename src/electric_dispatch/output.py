from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files only, never open a window
import matplotlib.pyplot as plt
import pandas as pd

from electric_dispatch.battery import BatteryParameters


def summarise(ledger: pd.DataFrame, params: BatteryParameters) -> pd.DataFrame:
    """Trading profit, fixed costs and net profit per calendar year."""
    yearly = ledger.groupby(ledger.index.year).agg(
        trading_profit_gbp=("cash_flow_gbp", "sum"),
        energy_sold_mwh=("grid_energy_mwh", lambda e: e[e > 0].sum()),
        cycles=("cycles_used", "max"),
    )
    yearly["cycles"] = yearly["cycles"].diff().fillna(yearly["cycles"])  # cycles within each year
    yearly["fixed_costs_gbp"] = params.fixed_cost_gbp_per_year
    yearly["net_profit_gbp"] = yearly["trading_profit_gbp"] - yearly["fixed_costs_gbp"]
    yearly.index.name = "year"
    return yearly.round(2)


def save_results(ledger: pd.DataFrame, summary: pd.DataFrame, output_dir: Path) -> None:
    """Write the full schedule, the yearly summary and a cumulative profit plot."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ledger.to_csv(output_dir / "schedule.csv")
    summary.to_csv(output_dir / "summary.csv")

    fig, ax = plt.subplots(figsize=(10, 4))
    ledger["cash_flow_gbp"].cumsum().plot(ax=ax)
    ax.set_title("Cumulative trading profit (Market 1)")
    ax.set_ylabel("£")
    ax.set_xlabel("")
    fig.tight_layout()
    fig.savefig(output_dir / "cumulative_profit.png", dpi=120)
    plt.close(fig)
