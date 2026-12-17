from dataclasses import dataclass
import pandas as pd
from electric_dispatch.battery import Battery

@dataclass
class Decision:
    action: str      # "charge", "discharge" or "idle"
    power_mw: float

IDLE = Decision("idle", 0.0)


class RollingThresholdStrategy:
    """
    Charge when the price is low and discharge when it is high,
    judged against the previous day's prices.
    """

    def __init__(self, window: int = 48, low_quantile: float = 0.25, high_quantile: float = 0.75) -> None:
        self.window = window
        self.low_quantile = low_quantile
        self.high_quantile = high_quantile

    def thresholds(self, prices: pd.Series) -> pd.DataFrame:
        past = prices.rolling(self.window)
        return pd.DataFrame(
            {
                "low": past.quantile(self.low_quantile).shift(1),
                "high": past.quantile(self.high_quantile).shift(1),
            }
        )

    def decide(self, price: float, low: float, high: float, battery: Battery, hours: float) -> Decision:
        if pd.isna(low) or pd.isna(high):
            return IDLE

        if price <= low:
            power_mw = battery.max_charge_mw(hours)
            return Decision("charge", power_mw) if power_mw > 0 else IDLE  # idle if already full

        round_trip_efficiency = (1 - battery.params.charge_loss_fraction) * (1 - battery.params.discharge_loss_fraction)
        # Only sell if the price covers the round-trip losses
        if price >= high and price * round_trip_efficiency > low:
            power_mw = battery.max_discharge_mw(hours)
            return Decision("discharge", power_mw) if power_mw > 0 else IDLE  # idle if empty

        return IDLE