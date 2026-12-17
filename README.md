# electric-dispatch
The model simulates a battery trading in Market 1, using a rolling threshold strategy. No future information was used to keep it realistic. The current price is compared to the rolling thresholds of the last 24 hours, if it is in the lower 25% the battery will charge at full power, if it is in the upper 25% the battery will discharge at full power, otherwise it will remain idle. 

## Run
``` python -m electric_dispatch ```

## Output
| File | Description |
|---|---|
| cumulative_profit.png | Cumulative trading profit over time |
| schedule.csv | Every half-hour: price, action, power, energy traded, cash flow, stored energy, cycles |
| summary.csv | Profit, energy sold and cycles per year|

## Simplifications
- Market 1 only
- Battery capacity degradation not considered