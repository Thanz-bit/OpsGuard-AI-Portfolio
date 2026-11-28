import os
import secrets

from fastapi import FastAPI, Header, HTTPException
from risk_engine import analyze_risks
from data_loader import load_data
from email_service import send_operational_alert
from alert_history import (
    reserve_alert,
    update_alert_status,
    get_alert_history
)

# 1. Initialize REST API
app = FastAPI(
    title="OpsGuard AI API",
    description="Industrial Operations Intelligence",
    version="1.0.0"
)


# 2. Health check endpoint
@app.get("/")
def health_check():

    return {
        "service": "OpsGuard AI",
        "status": "online",
        "version": "1.0.0"
    }


# 3. Operational risk endpoint
@app.get("/risks")
def get_operational_risks():

    orders, inventory = analyze_risks()

    _, _, settings = load_data()

    config = dict(zip(
        settings["parameter"],
        settings["value"]
    ))

    active_orders = len(orders)

    overdue_orders = int(
        (orders["days_remaining"] < 0).sum()
    )

    high_risk_orders = int(
        (orders["risk_level"] == "HIGH").sum()
    )

    medium_risk_orders = int(
        (orders["risk_level"] == "MEDIUM").sum()
    )

    stock_shortages = int(
        (inventory["shortage"] > 0).sum()
    )

    # 4. Determine alert level
    if high_risk_orders > 0 or stock_shortages > 0:

        alert_level = "HIGH"

    elif medium_risk_orders > 0:

        alert_level = "MEDIUM"

    else:

        alert_level = "NORMAL"

    # 5. Return operational data
    return {
        "status": "success",
        "data_source": "Synthetic demo data",
        "analysis_date": str(config["demo_date"])[:10],
        "active_orders": active_orders,
        "overdue_orders": overdue_orders,
        "high_risk_orders": high_risk_orders,
        "medium_risk_orders": medium_risk_orders,
        "stock_shortages": stock_shortages,
        "alert_level": alert_level,
        "requires_alert": alert_level == "HIGH"
    }



# 6. Automated email alert
@app.post("/alerts/send")
def send_alert(
    x_alert_token: str | None = Header(default=None)
):

    # Validate security token
    expected_token = os.getenv("ALERT_API_TOKEN")

    if (
        not expected_token
        or not x_alert_token
        or not secrets.compare_digest(
            x_alert_token, expected_token
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized request."
        )

    # Recheck operational risks
    risks = get_operational_risks()

    if not risks["requires_alert"]:

        return {
            "status": "skipped",
            "email_sent": False,
            "message": "No high operational risk detected."
        }

    # Prevent duplicate alerts
    alert_date, reserved = reserve_alert(
        risks["alert_level"]
    )

    if not reserved:

        return {
            "status": "skipped",
            "email_sent": False,
            "message": "Alert already recorded for today."
        }

    # Send operational report
    try:

        send_operational_alert()

    except Exception:

        update_alert_status(alert_date, "FAILED")

        raise HTTPException(
            status_code=502,
            detail="Email delivery failed. Manual review required."
        )

    update_alert_status(alert_date, "SENT")

    return {
        "status": "success",
        "email_sent": True,
        "alert_date": alert_date,
        "alert_level": risks["alert_level"],
        "high_risk_orders": risks["high_risk_orders"],
        "stock_shortages": risks["stock_shortages"],
        "message": "Operational alert sent successfully."
    }


# 7. Alert history endpoint
@app.get("/alerts/history")
def alert_history():

    return {
        "status": "success",
        "history": get_alert_history()
    }

