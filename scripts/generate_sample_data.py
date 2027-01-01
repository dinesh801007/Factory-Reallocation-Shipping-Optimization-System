"""Creates SYNTHETIC orders for testing. Not real company data."""
import numpy as np
import pandas as pd

from pathlib import Path

from factory_optimizer.data import CUSTOMERS, PRODUCTS, SHIP_DAYS, distance_km

rng = np.random.default_rng(42)
n = 3000
product = rng.choice(list(PRODUCTS), n)
city = rng.choice(list(CUSTOMERS), n)
mode = rng.choice(list(SHIP_DAYS), n)
factory = [PRODUCTS[p] for p in product]
km = np.array([distance_km(f, c) for f, c in zip(factory, city)])
lead = np.array([SHIP_DAYS[m] for m in mode]) + km / 400 + rng.normal(0, 0.7, n)
order = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D")
units = rng.integers(1, 20, n)

output = Path(__file__).resolve().parents[1] / "data" / "orders.csv"
output.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame({
    "order_date": order,
    "ship_date": order + pd.to_timedelta(np.maximum(lead.round(), 1), unit="D"),
    "ship_mode": mode, "city": city, "product": product, "factory": factory,
    "units": units, "sales": units * 250, "cost": units * 150,
}).to_csv(output, index=False)
print(f"Saved {output} (synthetic sample data)")
