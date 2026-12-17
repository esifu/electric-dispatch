from pathlib import Path
import pandas as pd

from electric_dispatch.battery import BatteryParameters

MARKET_1_SHEET = "Half-hourly data"
MARKET_2_SHEET = "Hourly data"

def load_market_prices(path: Path) -> tuple[pd.Series, pd.Series]:
    """
    Load market prices from Excel file.
    """
    market_1 = pd.read_excel(path, sheet_name=MARKET_1_SHEET, index_col=0).iloc[:, 0]
    market_2 = pd.read_excel(path, sheet_name=MARKET_2_SHEET, index_col=0).iloc[:, 0]

    market_1_prices = _rebuild_index(market_1, freq="30min")
    market_2_prices = _rebuild_index(market_2, freq="h")

    return market_1_prices, market_2_prices

def _rebuild_index(prices: pd.Series, freq: str) -> pd.Series:
    """
    Replace the index with a regular date range from first to last timestamp.
    Because of repeated timestamps in the original data due to clock change in the UK.
    """
    index = pd.date_range(start=prices.index[0].round(freq), end=prices.index[-1].round(freq), freq=freq)

    if len(prices) != len(index):
        raise ValueError(f"Length of prices ({len(prices)}) does not match length of index ({len(index)})")

    return prices.set_axis(index)

_PARAMETER_FIELDS = {
    "Max charging rate": "max_charge_rate_mw",
    "Max discharging rate": "max_discharge_rate_mw",
    "Max storage volume": "capacity_mwh",
    "Battery charging efficiency": "charge_loss_fraction",
    "Battery discharging efficiency": "discharge_loss_fraction",
    "Lifetime (1)": "lifetime_years",
    "Lifetime (2)": "lifetime_cycles",
    "Storage volume degradation rate": "degradation_pct_per_cycle",
    "Capex": "capex_gbp",
    "Fixed Operational Costs": "fixed_cost_gbp_per_year",
}

def load_battery_parameters(path: Path) -> BatteryParameters:
    """
    Load battery parameters from Excel file.
    """
    values = pd.read_excel(path, index_col=0)["Values"]
    kwargs = {field: float(values[label]) for label, field in _PARAMETER_FIELDS.items()}
    return BatteryParameters(**kwargs)

if __name__ == "__main__":
    m1, m2 = load_market_prices(Path("data/market_prices.xlsx"))
    print(len(m1), len(m2))
    print(load_battery_parameters(Path("data/battery_parameters.xlsx")))
