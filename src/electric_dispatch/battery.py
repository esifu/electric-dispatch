from dataclasses import dataclass

@dataclass(frozen=True)
class BatteryParameters:
    """Physical and financial parameters of the battery (from battery_parameters.xlsx)."""

    max_charge_rate_mw: float
    max_discharge_rate_mw: float
    capacity_mwh: float
    charge_loss_fraction: float
    discharge_loss_fraction: float
    lifetime_years: float
    lifetime_cycles: float
    degradation_pct_per_cycle: float
    capex_gbp: float
    fixed_cost_gbp_per_year: float
