"""Simulates moving each product to every other factory and ranks the moves."""
import pickle

import pandas as pd

from .data import FACTORIES, FEATURES, distance_km, load_data


def recommend(
    df,
    model,
    distance_multiplier=1.0,
    min_days_saved=0.0,
    capacities=None,
    months=1.0,
    moving_costs=None,
    day_value=0.0,
    min_roi=0.0,
):
    rows = []
    for product, orders in df.groupby("product"):
        current = orders["factory"].mode()[0]
        before = model.predict(orders[FEATURES]).mean()
        for factory in FACTORIES:
            if factory == current:
                continue
            sim = orders.copy()
            sim["distance_km"] = [
                distance_km(factory, c) * distance_multiplier for c in sim["city"]
            ]
            saved = before - model.predict(sim[FEATURES]).mean()
            moved_units_month = orders["units"].sum() / months
            current_load_month = (
                df[df["factory"] == factory]["units"].sum() / months
            )
            projected_load = current_load_month + moved_units_month
            capacity = capacities.get(factory) if capacities else None
            if capacity is not None and projected_load > capacity:
                continue
            moving_cost = moving_costs.get(product, 0) if moving_costs else 0
            monetary_savings = round(saved * len(orders)) * day_value
            net_benefit = monetary_savings - moving_cost
            roi_percent = (
                (net_benefit / moving_cost * 100) if moving_cost > 0 else float("inf")
            )
            monthly_savings = monetary_savings / months
            payback_months = (
                moving_cost / monthly_savings if monthly_savings > 0 else 0
            )
            if roi_percent < min_roi:
                continue
            rows.append({"product": product, "from": current, "to": factory,
                         "days_saved": round(saved, 2), "orders": len(orders),
                         "total_days_saved": round(saved * len(orders)),
                         "capacity": capacity,
                         "projected_load": round(projected_load, 1),
                         "moving_cost": moving_cost,
                         "net_benefit": round(net_benefit, 2),
                         "roi_percent": roi_percent,
                         "payback_months": round(payback_months, 1)})
    columns = ["product", "from", "to", "days_saved", "orders", "total_days_saved"]
    if not rows:
        return pd.DataFrame(columns=columns)
    result = pd.DataFrame(rows)
    return result[result["days_saved"] > min_days_saved].sort_values(
        "total_days_saved", ascending=False
    )


def recommend_all(
    df,
    model,
    distance_multiplier=1.0,
    min_days_saved=0.0,
    capacities=None,
    months=1.0,
    moving_costs=None,
    day_value=0.0,
    min_roi=0.0,
):
    """Find the best candidate factory for all filtered orders."""
    columns = [
        "from", "to", "days_saved", "orders", "total_days_saved",
        "capacity", "projected_load", "moving_cost", "net_benefit",
        "roi_percent", "payback_months",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)
    current = df["factory"].mode()[0]
    before = model.predict(df[FEATURES]).mean()
    rows = []
    for factory in FACTORIES:
        if factory == current:
            continue
        sim = df.copy()
        sim["distance_km"] = [
            distance_km(factory, city) * distance_multiplier
            for city in sim["city"]
        ]
        saved = before - model.predict(sim[FEATURES]).mean()
        candidate_existing_units = df[df["factory"] == factory]["units"].sum()
        moved_units_month = (df["units"].sum() - candidate_existing_units) / months
        current_load_month = candidate_existing_units / months
        projected_load = current_load_month + moved_units_month
        capacity = capacities.get(factory) if capacities else None
        if capacity is not None and projected_load > capacity:
            continue
        moving_cost = sum(
            moving_costs.get(product, 0) for product in df["product"].unique()
        ) if moving_costs else 0
        monetary_savings = round(saved * len(df)) * day_value
        net_benefit = monetary_savings - moving_cost
        roi_percent = (
            (net_benefit / moving_cost * 100) if moving_cost > 0 else float("inf")
        )
        monthly_savings = monetary_savings / months
        payback_months = (
            moving_cost / monthly_savings if monthly_savings > 0 else 0
        )
        if roi_percent < min_roi:
            continue
        rows.append({
            "from": current,
            "to": factory,
            "days_saved": round(saved, 2),
            "orders": len(df),
            "total_days_saved": round(saved * len(df)),
            "capacity": capacity,
            "projected_load": round(projected_load, 1),
            "moving_cost": moving_cost,
            "net_benefit": round(net_benefit, 2),
            "roi_percent": roi_percent,
            "payback_months": round(payback_months, 1),
        })
    result = pd.DataFrame(rows, columns=columns)
    if result.empty:
        return result
    return result[result["days_saved"] > min_days_saved].sort_values(
        "total_days_saved", ascending=False
    )


if __name__ == "__main__":
    from pathlib import Path
    model_path = Path(__file__).resolve().parents[2] / "models" / "model.pkl"
    with open(model_path, "rb") as f:
        model = pickle.load(f)
    result = recommend(load_data(), model)
    result.to_csv("recommendations.csv", index=False)
    print(result.to_string(index=False) if len(result) else "No move reduces lead time.")
