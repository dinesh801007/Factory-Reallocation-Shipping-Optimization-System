"""Data loading, cleaning and feature creation."""
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "orders.csv"

# name: (latitude, longitude)
FACTORIES = {"Pune": (18.52, 73.86), "Delhi": (28.61, 77.21), "Chennai": (13.08, 80.27)}
CUSTOMERS = {"Mumbai": (19.08, 72.88), "Jaipur": (26.91, 75.79), "Bengaluru": (12.97, 77.59),
             "Hyderabad": (17.39, 78.49), "Kolkata": (22.57, 88.36), "Lucknow": (26.85, 80.95)}
PRODUCTS = {"Product A": "Delhi", "Product B": "Pune", "Product C": "Chennai",
            "Product D": "Delhi", "Product E": "Chennai"}
SHIP_DAYS = {"Same Day": 0, "Express": 2, "Standard": 5}  # used only for sample data
FEATURES = ["distance_km", "ship_mode", "city", "units"]


def distance_km(factory, city):
    """Straight-line (haversine) distance."""
    lat1, lon1, lat2, lon2 = np.radians([*FACTORIES[factory], *CUSTOMERS[city]])
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def load_data(path=DEFAULT_DATA_PATH):
    path = Path(path)
    df = pd.read_csv(path, parse_dates=["order_date", "ship_date"])
    df = df.dropna().drop_duplicates()
    df["lead_days"] = (df["ship_date"] - df["order_date"]).dt.days
    df = df[df["lead_days"] >= 0].copy()
    df["distance_km"] = [distance_km(f, c) for f, c in zip(df["factory"], df["city"])]
    return df
