from pathlib import Path
import pandas as pd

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

if __name__ == "__main__":
    m1, m2 = load_market_prices(Path("data/market_prices.xlsx"))
    print(len(m1), len(m2))
