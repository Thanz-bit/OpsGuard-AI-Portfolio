
import json
from contextvars import ContextVar
from risk_engine import analyze_risks


# Store agent activity
tool_activity = ContextVar(
    "tool_activity",
    default=None
)


def record_tool(name, result):
    print(f"[TOOL] {name}", flush=True)

    activity = tool_activity.get()

    if activity is not None:
        activity.append(name)

    return result


# Tool 1: Operational summary
def get_operational_summary() -> str:
    """Returns operational KPIs and risk counts."""

    orders, inventory = analyze_risks()

    summary = {
        "active_orders": len(orders),
        "overdue_orders": int(
            (orders["days_remaining"] < 0).sum()
        ),
        "high_risk_orders": int(
            (orders["risk_level"] == "HIGH").sum()
        ),
        "medium_risk_orders": int(
            (orders["risk_level"] == "MEDIUM").sum()
        ),
        "low_risk_orders": int(
            (orders["risk_level"] == "LOW").sum()
        ),
        "stock_shortages": int(
            (inventory["shortage"] > 0).sum()
        )
    }

    return record_tool(
        "get_operational_summary",
        json.dumps(summary, indent=2)
    )


# Tool 2: Critical orders
def get_critical_orders() -> str:
    """Returns high-risk orders requiring urgent attention."""

    orders, _ = analyze_risks()

    critical = orders[
        orders["risk_level"] == "HIGH"
    ].sort_values("days_remaining")

    return record_tool(
        "get_critical_orders",
        critical.to_json(
            orient="records",
            date_format="iso"
        )
    )


# Tool 3: Inventory shortages
def get_inventory_shortages() -> str:
    """Returns products with shortages or low stock."""

    _, inventory = analyze_risks()

    shortages = inventory[
        (inventory["shortage"] > 0)
        | inventory["low_stock"]
    ].sort_values("shortage", ascending=False)

    return record_tool(
        "get_inventory_shortages",
        shortages.to_json(orient="records")
    )


# Tool 4: Customer risk
def get_customer_risk() -> str:
    """Returns orders that may affect customers."""

    orders, _ = analyze_risks()

    risks = orders[
        orders["risk_level"].isin(["HIGH", "MEDIUM"])
    ][[
        "customer",
        "order_id",
        "product",
        "days_remaining",
        "risk_level",
        "shortage"
    ]]

    return record_tool(
        "get_customer_risk",
        risks.to_json(orient="records")
    )


# Testing
if __name__ == "__main__":

    activity = []
    token = tool_activity.set(activity)

    try:
        print(get_operational_summary())
        print(get_critical_orders())
        print(get_inventory_shortages())
        print(get_customer_risk())

        print("\n=== AGENT ACTIVITY ===")

        for name in activity:
            print(name)

        print("Total tool calls:", len(activity))

    finally:
        tool_activity.reset(token)
