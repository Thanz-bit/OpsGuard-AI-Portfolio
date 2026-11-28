
import pandas as pd
from data_loader import load_data


def analyze_risks():
    orders, inventory, settings = load_data()

    # 1. Load system settings
    config = dict(zip(
        settings["parameter"],
        settings["value"]
    ))

    today = pd.Timestamp(config["demo_date"])
    due_soon = int(config["due_soon_days"])

    open_statuses = [
        status.strip()
        for status in config["open_statuses"].split(",")
    ]

    # 2. Filter active orders
    orders = orders[
        orders["status"].isin(open_statuses)
    ].copy()

    # 3. Calculate remaining days
    orders["due_date"] = pd.to_datetime(
        orders["due_date"]
    )

    orders["days_remaining"] = (
        orders["due_date"] - today
    ).dt.days

    # 4. Calculate total product demand
    demand = orders.groupby("sku")[
        "quantity"
    ].sum().rename("open_demand")

    inventory = inventory.merge(
        demand, on="sku", how="left"
    )

    inventory["open_demand"] = (
        inventory["open_demand"].fillna(0).astype(int)
    )

    # 5. Detect stock shortages
    inventory["shortage"] = (
        inventory["open_demand"]
        - inventory["stock_available"]
    ).clip(lower=0)

    inventory["low_stock"] = (
        inventory["stock_available"]
        < inventory["minimum_stock"]
    )

    # 6. Combine order and inventory information
    orders = orders.merge(
        inventory[[
            "sku", "product", "shortage", "low_stock"
        ]],
        on="sku",
        how="left",
        validate="many_to_one"
    )

    # 7. Classify risk levels
    orders["risk_level"] = "LOW"

    orders.loc[
        orders["days_remaining"].between(0, due_soon)
        | orders["low_stock"],
        "risk_level"
    ] = "MEDIUM"

    orders.loc[
        (orders["days_remaining"] < 0)
        | (orders["shortage"] > 0),
        "risk_level"
    ] = "HIGH"

    return orders, inventory


if __name__ == "__main__":
    orders, inventory = analyze_risks()

    print("=== OPSGUARD AI RISK REPORT ===")

    print("\n=== ORDER RISK ===")
    print(orders[[
        "order_id",
        "product",
        "days_remaining",
        "risk_level"
    ]].to_string(index=False))

    print("\n=== INVENTORY RISK ===")
    print(inventory[[
        "product",
        "stock_available",
        "open_demand",
        "shortage",
        "low_stock"
    ]].to_string(index=False))

    print("\n=== SUMMARY ===")
    print("Active Orders:", len(orders))
    print("Overdue Orders:",
          (orders["days_remaining"] < 0).sum())
    print("High Risk Orders:",
          (orders["risk_level"] == "HIGH").sum())
    print("Stock Shortages:",
          (inventory["shortage"] > 0).sum())
