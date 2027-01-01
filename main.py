import pickle
from io import BytesIO

import pandas as pd
import pydeck as pdk
import streamlit as st
from factory_optimizer.data import FEATURES, FACTORIES, distance_km, load_data
from factory_optimizer.map_data import (
    customer_points,
    factory_points,
    recommendation_routes,
    shipping_routes,
)
from factory_optimizer.recommend import recommend, recommend_all

st.set_page_config(
    page_title="Factory optimization dashboard",
    page_icon=":material/local_shipping:",
    layout="wide",
)


@st.cache_data
def load_orders():
    return load_data()


@st.cache_resource
def load_model():
    from pathlib import Path
    model_path = Path(__file__).resolve().parent / "models" / "model.pkl"
    with open(model_path, "rb") as f:
        return pickle.load(f)


def excel_bytes(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    return output.getvalue()


def scenario_metrics(
    df,
    model,
    destination=None,
    moving_cost=0,
    day_value=0,
    capacity=None,
    months=1.0,
    distance_multiplier=1.0,
):
    current_average = df["lead_days"].mean()
    if destination is None:
        return {
            "average_lead": current_average,
            "days_saved": 0,
            "total_days_saved": 0,
            "moving_cost": 0,
            "net_benefit": 0,
            "roi_percent": 0,
            "projected_load": None,
            "capacity_ok": True,
        }
    before = model.predict(df[FEATURES]).mean()
    sim = df.copy()
    sim["distance_km"] = [
        distance_km(destination, city) * distance_multiplier
        for city in sim["city"]
    ]
    after = model.predict(sim[FEATURES]).mean()
    days_saved = before - after
    total_days_saved = days_saved * len(df)
    monetary_savings = total_days_saved * day_value
    net_benefit = monetary_savings - moving_cost
    roi_percent = (
        (net_benefit / moving_cost * 100) if moving_cost > 0 else float("inf")
    )
    candidate_existing = df[df["factory"] == destination]["units"].sum()
    moved_units = (df["units"].sum() - candidate_existing) / months
    projected_load = candidate_existing / months + moved_units
    capacity_ok = capacity is None or projected_load <= capacity
    return {
        "average_lead": after,
        "days_saved": days_saved,
        "total_days_saved": total_days_saved,
        "moving_cost": moving_cost,
        "net_benefit": net_benefit,
        "roi_percent": roi_percent,
        "projected_load": projected_load,
        "capacity_ok": capacity_ok,
    }


def echarts_bar(data, x, y, title, alt):
    return {
        "tooltip": {"trigger": "axis"},
        "dataset": {"source": data},
        "xAxis": {"type": "category", "name": title},
        "yAxis": {"type": "value"},
        "series": [
            {
                "type": "bar",
                "encode": {"x": x, "y": y},
                "itemStyle": {"borderRadius": 4},
            }
        ],
    }


st.title("Factory reallocation and shipping optimization")
st.caption("Interactive dashboard for synthetic order data.")

df = load_orders()
model = load_model()

with st.sidebar:
    st.header("Filters")
    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    date_range = st.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date = end_date = date_range
    cities = st.multiselect(
        "Cities / regions", sorted(df["city"].unique()), default=[]
    )
    st.divider()
    st.header("What-if scenario")
    distance_percent = st.slider(
        "Road distance adjustment",
        min_value=50,
        max_value=200,
        value=100,
        step=5,
        format="%d%%",
    )
    min_days_saved = st.slider(
        "Minimum savings per order",
        min_value=0.0,
        max_value=2.0,
        value=0.0,
        step=0.1,
        format="%.1f days",
    )
    st.caption(
        "Distance adjustment changes candidate factory distances. "
        "Minimum savings filters weaker recommendations."
    )
    st.divider()
    st.header("Monthly factory capacity")
    factory_capacity = {}
    for factory in FACTORIES:
        factory_capacity[factory] = st.number_input(
            f"{factory} capacity (units/month)",
            min_value=0,
            value=2500,
            step=100,
            key=f"capacity_{factory}",
        )
    st.divider()
    st.header("Moving cost and ROI")
    day_value = st.number_input(
        "Value of one saved day",
        min_value=0,
        value=1000,
        step=100,
        key="day_value",
    )
    moving_costs = {}
    for product in sorted(df["product"].unique()):
        moving_costs[product] = st.number_input(
            f"{product} moving cost",
            min_value=0,
            value=10000,
            step=1000,
            key=f"moving_cost_{product}",
        )
    min_roi = st.slider(
        "Minimum ROI",
        min_value=0,
        max_value=300,
        value=0,
        step=5,
        format="%d%%",
        key="min_roi",
    )

filtered = df[
    (df["order_date"].dt.date >= start_date)
    & (df["order_date"].dt.date <= end_date)
].copy()
if cities:
    filtered = filtered[filtered["city"].isin(cities)].copy()

distance_multiplier = distance_percent / 100
months_in_filter = max(
    1.0,
    (end_date - start_date).days / 30.4375,
)
result = recommend(
    filtered,
    model,
    distance_multiplier=distance_multiplier,
    min_days_saved=min_days_saved,
    capacities=factory_capacity,
    months=months_in_filter,
    moving_costs=moving_costs,
    day_value=day_value,
    min_roi=min_roi,
)
all_move_result = recommend_all(
    filtered,
    model,
    distance_multiplier=distance_multiplier,
    min_days_saved=min_days_saved,
    capacities=factory_capacity,
    months=months_in_filter,
    moving_costs=moving_costs,
    day_value=day_value,
    min_roi=min_roi,
)

product = st.selectbox(
    "Product", ["All", *sorted(filtered["product"].unique())]
)
if product != "All":
    result = result[result["product"] == product]

potential_savings = int(result["total_days_saved"].sum()) if not result.empty else 0

with st.container(horizontal=True):
    st.metric("Orders", f"{len(filtered):,}", border=True)
    st.metric(
        "Average lead time",
        f"{filtered['lead_days'].mean():.1f} days" if not filtered.empty else "N/A",
        border=True,
    )
    st.metric(
        "Average distance",
        f"{filtered['distance_km'].mean():.0f} km" if not filtered.empty else "N/A",
        border=True,
    )
    st.metric("Units", f"{filtered['units'].sum():,}" if not filtered.empty else "0", border=True)
    st.metric("Potential days saved", f"{potential_savings:,}", border=True)

st.subheader("Operations dashboard")
lead_by_factory = (
    filtered.groupby("factory", as_index=False)["lead_days"].mean()
    .rename(columns={"lead_days": "Average lead days"})
)
lead_distribution = (
    filtered["lead_days"].value_counts().sort_index().rename_axis("Lead days")
    .reset_index(name="Orders")
)
orders_by_product = (
    filtered["product"].value_counts().rename_axis("Product")
    .reset_index(name="Orders")
)

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.echarts_chart(
        echarts_bar(
            lead_by_factory,
            "factory",
            "Average lead days",
            "Factory",
            "Average lead time by factory",
        ),
        alt="Average lead time by factory for the filtered orders",
    )
with chart_col2:
    st.echarts_chart(
        echarts_bar(
            lead_distribution,
            "Lead days",
            "Orders",
            "Lead days",
            "Lead-time distribution",
        ),
        alt="Distribution of lead time in whole days for the filtered orders",
    )

st.echarts_chart(
    echarts_bar(
        orders_by_product,
        "Product",
        "Orders",
        "Product",
        "Orders by product",
    ),
    alt="Number of filtered orders by product",
)

st.subheader("Clear action to take")
if all_move_result.empty:
    st.success("No move meets the selected savings, capacity, or ROI criteria.")
else:
    best_all_move = all_move_result.iloc[0]
    st.info(
        f"Use **{best_all_move['to']}** as the candidate factory for "
        f"**all filtered orders**. Expected saving: "
        f"**{best_all_move['days_saved']:.2f} days per order** "
        f"and **{int(best_all_move['total_days_saved'])} total days** "
        f"for **{int(best_all_move['orders'])} orders**."
    )
    current_load = (
        filtered[filtered["factory"] == best_all_move["to"]]["units"].sum()
        / months_in_filter
    )
    st.caption(
        f"Capacity check: {best_all_move['to']} current load "
        f"{current_load:.0f} units/month, projected load "
        f"{best_all_move['projected_load']:.0f} units/month, "
        f"capacity {int(best_all_move['capacity'])} units/month."
    )
    roi_text = (
        "unlimited (zero moving cost)"
        if best_all_move["roi_percent"] == float("inf")
        else f"{best_all_move['roi_percent']:.1f}%"
    )
    st.caption(
        f"Financial check: moving cost {int(best_all_move['moving_cost'])} "
        f"currency units, net benefit {int(best_all_move['net_benefit'])} "
        f"currency units, ROI {roi_text}, payback "
        f"{best_all_move['payback_months']:.1f} months."
    )
    st.caption(
        "Next step: confirm factory capacity, moving cost, and customer delivery "
        "requirements before changing production."
    )

st.subheader("Scenario comparison")
current_factory = filtered["factory"].mode()[0] if not filtered.empty else None
recommended_destination = (
    all_move_result.iloc[0]["to"] if not all_move_result.empty else None
)
custom_options = [factory for factory in FACTORIES if factory != current_factory]
custom_default = (
    custom_options.index(recommended_destination)
    if recommended_destination in custom_options
    else 0
)
custom_destination = st.selectbox(
    "Custom destination factory",
    custom_options,
    index=custom_default,
    key="custom_destination",
)
all_moving_cost = sum(
    moving_costs.get(product, 0) for product in filtered["product"].unique()
)
current_scenario = scenario_metrics(filtered, model)
current_capacity_load = (
    filtered[filtered["factory"] == current_factory]["units"].sum()
    / months_in_filter
    if current_factory
    else 0
)
current_scenario["projected_load"] = current_capacity_load
current_scenario["capacity_ok"] = (
    current_capacity_load <= factory_capacity[current_factory]
    if current_factory
    else True
)
recommended_scenario = scenario_metrics(
    filtered,
    model,
    destination=recommended_destination,
    moving_cost=all_moving_cost,
    day_value=day_value,
    capacity=(
        factory_capacity[recommended_destination]
        if recommended_destination
        else None
    ),
    months=months_in_filter,
    distance_multiplier=distance_multiplier,
)
custom_scenario = scenario_metrics(
    filtered,
    model,
    destination=custom_destination,
    moving_cost=all_moving_cost,
    day_value=day_value,
    capacity=factory_capacity[custom_destination],
    months=months_in_filter,
    distance_multiplier=distance_multiplier,
)

scenario_col1, scenario_col2, scenario_col3 = st.columns(3)
with scenario_col1:
    st.metric("Current operations", f"{current_scenario['average_lead']:.1f} days", border=True)
    st.caption(f"Current factory: {current_factory}")
    st.metric("Days saved", "0", border=True)
    st.metric("Total days saved", "0", border=True)
    st.metric("Moving cost", "0", border=True)
    st.metric("Net benefit", "0", border=True)
    st.metric("ROI", "0%", border=True)
    st.caption(
        "Capacity: "
        + ("OK" if current_scenario["capacity_ok"] else "Over capacity")
    )
with scenario_col2:
    if recommended_destination:
        st.metric(
            "Recommended move",
            f"{recommended_scenario['average_lead']:.1f} days",
            border=True,
        )
        st.caption(f"Destination: {recommended_destination}")
        st.metric(
            "Days saved / order",
            f"{recommended_scenario['days_saved']:.2f}",
            border=True,
        )
        st.metric(
            "Total days saved",
            f"{int(recommended_scenario['total_days_saved'])}",
            border=True,
        )
        st.metric(
            "Moving cost",
            f"{int(recommended_scenario['moving_cost'])}",
            border=True,
        )
        st.metric(
            "Net benefit",
            f"{int(recommended_scenario['net_benefit'])}",
            border=True,
        )
        recommended_roi = (
            "Unlimited"
            if recommended_scenario["roi_percent"] == float("inf")
            else f"{recommended_scenario['roi_percent']:.1f}%"
        )
        st.metric("ROI", recommended_roi, border=True)
        st.caption(
            "Capacity: "
            + (
                "OK"
                if recommended_scenario["capacity_ok"]
                else "Over capacity"
            )
        )
    else:
        st.metric("Recommended move", "No feasible move", border=True)
        st.caption("No move met savings, capacity, or ROI criteria.")
with scenario_col3:
    st.metric(
        "Custom destination",
        f"{custom_scenario['average_lead']:.1f} days",
        border=True,
    )
    st.caption(f"Destination: {custom_destination}")
    st.metric(
        "Days saved / order",
        f"{custom_scenario['days_saved']:.2f}",
        border=True,
    )
    st.metric(
        "Total days saved",
        f"{int(custom_scenario['total_days_saved'])}",
        border=True,
    )
    st.metric(
        "Moving cost",
        f"{int(custom_scenario['moving_cost'])}",
        border=True,
    )
    st.metric(
        "Net benefit",
        f"{int(custom_scenario['net_benefit'])}",
        border=True,
    )
    custom_roi = (
        "Unlimited"
        if custom_scenario["roi_percent"] == float("inf")
        else f"{custom_scenario['roi_percent']:.1f}%"
    )
    st.metric("ROI", custom_roi, border=True)
    st.caption(
        "Capacity: "
        + ("OK" if custom_scenario["capacity_ok"] else "Over capacity")
    )

st.caption(
    "Scenario results use all currently filtered orders. Recommended uses the "
    "best feasible move; Custom uses the selected destination factory."
)

st.subheader("Shipping map")
map_city1, map_city2 = st.columns([3, 1])
with map_city1:
    map_cities = st.multiselect(
        "Show cities",
        sorted(filtered["city"].unique()),
        default=[],
        key="shipping_map_cities",
        help="Leave empty to show all cities in the filtered data.",
    )
with map_city2:
    map_zoom = st.slider(
        "Zoom", min_value=3, max_value=10, value=4, key="shipping_map_zoom"
    )
show_routes = st.toggle(
    "Show actual shipping routes",
    value=True,
    key="shipping_map_routes",
)
show_moves = st.toggle(
    "Show recommended move lines",
    value=True,
    key="shipping_map_moves",
)

map_filtered = filtered.copy()
if product != "All":
    map_filtered = map_filtered[map_filtered["product"] == product].copy()
if map_cities:
    map_filtered = map_filtered[map_filtered["city"].isin(map_cities)].copy()

customer_data = customer_points(map_filtered)
factory_data = factory_points(map_filtered)
route_data = shipping_routes(map_filtered)
move_data = recommendation_routes(result.head(5))

visible_scale = 2 ** (map_zoom - 3)
visible_lat_span = 30 / visible_scale
visible_lon_span = 45 / visible_scale
visible_bounds = {
    "min_lat": 21.0 - visible_lat_span / 2,
    "max_lat": 21.0 + visible_lat_span / 2,
    "min_lon": 78.0 - visible_lon_span / 2,
    "max_lon": 78.0 + visible_lon_span / 2,
}

move_endpoint_rows = []
for _, route in move_data.iterrows():
    endpoints_visible = (
        visible_bounds["min_lat"] <= route["from_lat"] <= visible_bounds["max_lat"]
        and visible_bounds["min_lon"] <= route["from_lon"] <= visible_bounds["max_lon"]
        and visible_bounds["min_lat"] <= route["to_lat"] <= visible_bounds["max_lat"]
        and visible_bounds["min_lon"] <= route["to_lon"] <= visible_bounds["max_lon"]
    )
    if endpoints_visible:
        for lat, lon in [
            (route["from_lat"], route["from_lon"]),
            (route["to_lat"], route["to_lon"]),
        ]:
            endpoint = route.copy()
            endpoint["lat"] = lat
            endpoint["lon"] = lon
            move_endpoint_rows.append(endpoint)
move_endpoint_data = pd.DataFrame(move_endpoint_rows)

layers = []
if not factory_data.empty:
    layers.append(
        pdk.Layer(
            "ScatterplotLayer",
            data=factory_data,
            get_position="[lon, lat]",
            get_radius=32000,
            get_fill_color="[255, 75, 75, 220]",
            get_line_color="[255, 255, 255, 220]",
            line_width_min_pixels=1,
            pickable=True,
        )
    )
    layers.append(
        pdk.Layer(
            "TextLayer",
            data=factory_data,
            get_position="[lon, lat]",
            get_text="factory",
            get_size=14,
            get_color="[255, 255, 255, 255]",
            get_text_anchor='"middle"',
            get_alignment_baseline='"center"',
        )
    )
if not customer_data.empty:
    layers.append(
        pdk.Layer(
            "ScatterplotLayer",
            data=customer_data,
            get_position="[lon, lat]",
            get_radius=18000,
            get_fill_color="[28, 131, 225, 210]",
            get_line_color="[255, 255, 255, 220]",
            line_width_min_pixels=1,
            pickable=True,
        )
    )
    layers.append(
        pdk.Layer(
            "TextLayer",
            data=customer_data,
            get_position="[lon, lat]",
            get_text="city",
            get_size=12,
            get_color="[255, 255, 255, 255]",
            get_text_anchor='"middle"',
            get_alignment_baseline='"center"',
        )
    )
if show_routes and not route_data.empty:
    layers.append(
        pdk.Layer(
            "ArcLayer",
            data=route_data,
            get_source_position="[from_lon, from_lat]",
            get_target_position="[to_lon, to_lat]",
            get_width=2,
            get_source_color="[255, 75, 75, 180]",
            get_target_color="[28, 131, 225, 180]",
            pickable=True,
        )
    )
if show_moves and not move_data.empty:
    layers.append(
        pdk.Layer(
            "ArcLayer",
            data=move_data,
            get_source_position="[from_lon, from_lat]",
            get_target_position="[to_lon, to_lat]",
            get_width=4,
            get_source_color="[255, 180, 0, 220]",
            get_target_color="[0, 200, 120, 220]",
            pickable=False,
        )
    )
if show_moves and not move_endpoint_data.empty:
    layers.append(
        pdk.Layer(
            "ScatterplotLayer",
            data=move_endpoint_data,
            get_position="[lon, lat]",
            get_radius=12000,
            get_fill_color="[0, 200, 120, 180]",
            get_line_color="[255, 255, 255, 220]",
            line_width_min_pixels=1,
            pickable=True,
        )
    )

tooltip = {
    "html": (
        "<b>{city}{factory}</b><br/>"
        "Orders: {orders}<br/>Units: {units}<br/>"
        "Average lead: {avg_lead}<br/>Average distance: {avg_distance}<br/>"
        "Exceptions: {exception_count}<br/>"
        "Product: {product}<br/>Move: {from} to {to}<br/>"
        "Days saved: {days_saved}<br/>Total days saved: {total_days_saved}"
    ),
    "style": {"backgroundColor": "#1e293b", "color": "white"},
}
deck = pdk.Deck(
    layers=layers,
    initial_view_state=pdk.ViewState(
        latitude=21.0,
        longitude=78.0,
        zoom=map_zoom,
        pitch=25,
    ),
    tooltip=tooltip,
    map_style="light",
    controller=False,
)
st.pydeck_chart(
    deck,
    height=520,
    alt="Shipping map with factories, customer cities, routes and recommended moves",
)
st.caption(
    "Red = factory, blue = customer, red-to-blue = actual route, "
    "orange-to-green = recommended move. Hover for relevant details."
)

st.subheader("Exception alerts")
long_threshold = filtered["lead_days"].quantile(0.95) if not filtered.empty else 0
distance_threshold = (
    filtered["distance_km"].quantile(0.95) if not filtered.empty else 0
)
long_lead_count = int((filtered["lead_days"] >= long_threshold).sum())
high_distance_count = int((filtered["distance_km"] >= distance_threshold).sum())
factory_avg = filtered.groupby("factory")["lead_days"].mean()
overall_avg = filtered["lead_days"].mean() if not filtered.empty else 0
factories_above_avg = sorted(factory_avg[factory_avg > overall_avg].index)

if long_lead_count:
    st.warning(f"{long_lead_count} orders are at or above the 95th-percentile lead time.")
if high_distance_count:
    st.warning(
        f"{high_distance_count} orders are at or above the 95th-percentile distance."
    )
if factories_above_avg:
    st.warning(
        "Factories above overall average lead time: "
        + ", ".join(factories_above_avg)
    )
if not (long_lead_count or high_distance_count or factories_above_avg):
    st.success("No exception alerts for this selection.")

st.subheader("Recommended moves")
if result.empty:
    st.info("No move meets the selected savings, capacity, or ROI criteria.")
else:
    st.dataframe(
        result,
        hide_index=True,
        alt="Ranked factory reallocation recommendations",
        column_config={
            "days_saved": st.column_config.NumberColumn("Days saved / order", format="%.2f"),
            "total_days_saved": st.column_config.NumberColumn("Total days saved", format="%,d"),
        },
    )
    export_col1, export_col2 = st.columns(2)
    with export_col1:
        st.download_button(
            "Download recommendations CSV",
            result.to_csv(index=False),
            "recommendations.csv",
            "text/csv",
            width="stretch",
        )
    with export_col2:
        st.download_button(
            "Download recommendations Excel",
            excel_bytes(result),
            "recommendations.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )

st.subheader("Filtered orders and exception flags")
orders_export = filtered.copy()
if not orders_export.empty:
    long_mask = orders_export["lead_days"] >= long_threshold
    distance_mask = orders_export["distance_km"] >= distance_threshold
    orders_export["exception"] = [
        "; ".join(
            flag
            for flag, active in (
                ("Long lead", long),
                ("High distance", high),
            )
            if active
        )
        or "Normal"
        for long, high in zip(long_mask, distance_mask)
    ]
st.dataframe(
    orders_export,
    hide_index=True,
    alt="Filtered orders with long lead and high distance exception flags",
)
if not orders_export.empty:
    export_col1, export_col2 = st.columns(2)
    with export_col1:
        st.download_button(
            "Download filtered orders CSV",
            orders_export.to_csv(index=False),
            "filtered_orders.csv",
            "text/csv",
            width="stretch",
        )
    with export_col2:
        st.download_button(
            "Download filtered orders Excel",
            excel_bytes(orders_export),
            "filtered_orders.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )
