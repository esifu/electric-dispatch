import argparse
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
from electric_dispatch.data_loader import load_battery_parameters, load_market_prices
from electric_dispatch.output import save_results, summarise
from electric_dispatch.simulator import run_simulation
from electric_dispatch.strategy import RollingThresholdStrategy


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate a battery trading in Market 1.")
    parser.add_argument("--data-dir", type=Path, default=PROJECT_ROOT / "data")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "results")
    args = parser.parse_args()

    params = load_battery_parameters(args.data_dir / "battery_parameters.xlsx")
    market_1_prices, _market_2_prices = load_market_prices(args.data_dir / "market_prices.xlsx")

    ledger = run_simulation(market_1_prices, params, RollingThresholdStrategy())
    summary = summarise(ledger, params)
    save_results(ledger, summary, args.output_dir)

    print(summary.to_string())
    print(f"\nTotal net profit 2018-2020: £{summary['net_profit_gbp'].sum():,.0f}")
    print(f"Results written to {args.output_dir}/")


if __name__ == "__main__":
    main()
