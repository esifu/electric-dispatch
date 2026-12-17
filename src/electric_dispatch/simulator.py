import pandas as pd

from electric_dispatch.battery import Battery, BatteryParameters
from electric_dispatch.strategy import RollingThresholdStrategy


def run_simulation(
    prices: pd.Series, params: BatteryParameters, strategy: RollingThresholdStrategy
) -> pd.DataFrame:
    """
    Simulate the battery trading in Market 1 .
    """

    battery = Battery(params)
    hours = pd.Timedelta(prices.index.freq).total_seconds() / 3600  # interval length, e.g. 0.5
    thresholds = strategy.thresholds(prices)

    rows = []
    for timestamp, price, low, high in zip(prices.index, prices, thresholds["low"], thresholds["high"]):
        decision = strategy.decide(price, low, high, battery, hours)

        if decision.action == "charge":
            grid_energy_mwh = -battery.charge(decision.power_mw, hours)
        elif decision.action == "discharge":
            grid_energy_mwh = battery.discharge(decision.power_mw, hours)
        else:
            grid_energy_mwh = 0.0

        rows.append(
            {
                "timestamp": timestamp,
                "price_gbp_per_mwh": price,
                "action": decision.action,
                "power_mw": decision.power_mw,
                "grid_energy_mwh": grid_energy_mwh,
                "cash_flow_gbp": grid_energy_mwh * price,
                "current_charge_mwh": battery.current_charge_mwh,
                "cycles_used": battery.cycles_used,
            }
        )

    return pd.DataFrame(rows).set_index("timestamp")
