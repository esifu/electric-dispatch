from dataclasses import dataclass

@dataclass(frozen=True)
class BatteryParameters:
    """
    Physical and financial parameters of the battery (from battery_parameters.xlsx).
    """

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

class Battery:
    """
    Tracks the battery's state and enforces physical limitations.
    """

    def __init__(self, params: BatteryParameters) -> None:
        self.params = params
        self.capacity_mwh = params.capacity_mwh
        self.current_charge_mwh = 0.0
        self.cycles_used = 0.0

    def max_charge_mw(self, hours: float) -> float:
        rate_limit_mw = self.params.max_charge_rate_mw
        room_mwh = self.capacity_mwh - self.current_charge_mwh
        energy_from_grid_mwh = room_mwh / (1 - self.params.charge_loss_fraction)
        room_limit_mw = energy_from_grid_mwh / hours

        return min(rate_limit_mw, room_limit_mw)

    def max_discharge_mw(self, hours: float) -> float:
        rate_limit_mw = self.params.max_discharge_rate_mw
        stored_mwh = self.current_charge_mwh
        energy_to_grid_mwh = stored_mwh * (1 - self.params.discharge_loss_fraction)
        energy_limit_mw = energy_to_grid_mwh / hours

        return min(rate_limit_mw, energy_limit_mw)

    def charge(self, power_mw: float, hours: float) -> float:
        if power_mw < 0 or power_mw > self.max_charge_mw(hours):
            raise ValueError(f"Charging power {power_mw} MW exceeds max {self.max_charge_mw(hours)} MW")

        energy_from_grid_mwh = power_mw * hours
        energy_stored_mwh = energy_from_grid_mwh * (1 - self.params.charge_loss_fraction)
        self.current_charge_mwh += energy_stored_mwh

        return energy_from_grid_mwh

    def discharge(self, power_mw: float, hours: float) -> float:
        if power_mw < 0 or power_mw > self.max_discharge_mw(hours):
            raise ValueError(f"Discharging power {power_mw} MW exceeds max {self.max_discharge_mw(hours)} MW")

        energy_to_grid_mwh = power_mw * hours
        energy_from_battery_mwh = energy_to_grid_mwh / (1 - self.params.discharge_loss_fraction)
        self.current_charge_mwh -= energy_from_battery_mwh

        self.cycles_used += energy_from_battery_mwh / self.capacity_mwh

        return energy_to_grid_mwh