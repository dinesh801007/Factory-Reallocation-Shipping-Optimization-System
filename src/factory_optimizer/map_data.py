"""Prepare simple shipping map points and routes."""
import pandas as pd

from .data import CUSTOMERS, FACTORIES


def customer_points(df):
    if df.empty:
        return pd.DataFrame()
    result = df.groupby("city").agg(
        orders=("city", "size"),
        units=("units", "sum"),
        avg_lead=("lead_days", "mean"),
        avg_distance=("distance_km", "mean"),
    ).reset_index()
    result["lat"] = result["city"].map(lambda city: CUSTOMERS[city][0])
    result["lon"] = result["city"].map(lambda city: CUSTOMERS[city][1])
    flagged = df.assign(
        exception=df["lead_days"].ge(df["lead_days"].quantile(0.95))
        | df["distance_km"].ge(df["distance_km"].quantile(0.95))
    )
    result["exception_count"] = result["city"].map(
        flagged.groupby("city")["exception"].sum()
    )
    result["factory"] = ""
    result["product"] = ""
    result["from"] = ""
    result["to"] = ""
    result["days_saved"] = ""
    result["total_days_saved"] = ""
    return result


def factory_points(df):
    if df.empty:
        return pd.DataFrame()
    result = df.groupby("factory").agg(
        orders=("factory", "size"),
        units=("units", "sum"),
        avg_lead=("lead_days", "mean"),
        avg_distance=("distance_km", "mean"),
    ).reset_index()
    result["lat"] = result["factory"].map(lambda factory: FACTORIES[factory][0])
    result["lon"] = result["factory"].map(lambda factory: FACTORIES[factory][1])
    flagged = df.assign(
        exception=df["lead_days"].ge(df["lead_days"].quantile(0.95))
        | df["distance_km"].ge(df["distance_km"].quantile(0.95))
    )
    result["exception_count"] = result["factory"].map(
        flagged.groupby("factory")["exception"].sum()
    )
    result["city"] = ""
    result["product"] = ""
    result["from"] = ""
    result["to"] = ""
    result["days_saved"] = ""
    result["total_days_saved"] = ""
    return result


def shipping_routes(df):
    if df.empty:
        return pd.DataFrame()
    result = df.groupby(["factory", "city"]).agg(
        orders=("city", "size"),
        units=("units", "sum"),
        avg_lead=("lead_days", "mean"),
        avg_distance=("distance_km", "mean"),
    ).reset_index()
    result["from_lat"] = result["factory"].map(lambda factory: FACTORIES[factory][0])
    result["from_lon"] = result["factory"].map(lambda factory: FACTORIES[factory][1])
    result["to_lat"] = result["city"].map(lambda city: CUSTOMERS[city][0])
    result["to_lon"] = result["city"].map(lambda city: CUSTOMERS[city][1])
    flagged = df.assign(
        exception=df["lead_days"].ge(df["lead_days"].quantile(0.95))
        | df["distance_km"].ge(df["distance_km"].quantile(0.95))
    )
    route_exceptions = flagged.groupby(["factory", "city"])["exception"].sum()
    result["exception_count"] = result.set_index(["factory", "city"]).index.map(
        route_exceptions
    )
    result["product"] = ""
    result["from"] = ""
    result["to"] = ""
    result["days_saved"] = ""
    result["total_days_saved"] = ""
    return result


def recommendation_routes(recommendations):
    if recommendations.empty:
        return pd.DataFrame()
    result = recommendations.copy()
    result["from_lat"] = result["from"].map(lambda factory: FACTORIES[factory][0])
    result["from_lon"] = result["from"].map(lambda factory: FACTORIES[factory][1])
    result["to_lat"] = result["to"].map(lambda factory: FACTORIES[factory][0])
    result["to_lon"] = result["to"].map(lambda factory: FACTORIES[factory][1])
    result["city"] = ""
    result["factory"] = ""
    result["units"] = 0
    result["avg_lead"] = ""
    result["avg_distance"] = ""
    result["exception_count"] = 0
    return result
