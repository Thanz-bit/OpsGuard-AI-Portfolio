
import os
import ssl
import smtplib

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv

from risk_engine import analyze_risks
from report_generator import generate_pdf_report


# 1. Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


# 2. Send operational alert
def send_operational_alert():

    smtp_host = os.getenv(
        "SMTP_HOST", "smtp.gmail.com"
    )

    smtp_port = int(
        os.getenv("SMTP_PORT", "465")
    )

    sender = os.getenv("SMTP_EMAIL")
    password = os.getenv("SMTP_PASSWORD")
    recipient = os.getenv("ALERT_RECIPIENT")

    if not all([sender, password, recipient]):
        raise ValueError(
            "SMTP configuration is incomplete."
        )

    # 3. Analyze operational risks
    orders, inventory = analyze_risks()

    active_orders = len(orders)

    overdue_orders = int(
        (orders["days_remaining"] < 0).sum()
    )

    high_risk_orders = int(
        (orders["risk_level"] == "HIGH").sum()
    )

    stock_shortages = int(
        (inventory["shortage"] > 0).sum()
    )

    # 4. Determine alert level
    if high_risk_orders > 0 or stock_shortages > 0:
        alert_level = "HIGH RISK"

    elif (orders["risk_level"] == "MEDIUM").any():
        alert_level = "MEDIUM RISK"

    else:
        alert_level = "NORMAL"

    # 5. Generate PDF attachment
    pdf_report = generate_pdf_report(
        orders,
        inventory
    )

    # 6. Create email
    message = EmailMessage()

    message["Subject"] = (
        f"[{alert_level}] OpsGuard AI - Operational Report"
    )

    message["From"] = sender
    message["To"] = recipient

    message.set_content(f"""
Dear Operations Manager,

OpsGuard AI has completed an operational assessment.

OPERATIONAL SUMMARY

Active Orders: {active_orders}
Overdue Orders: {overdue_orders}
High Risk Orders: {high_risk_orders}
Inventory Shortages: {stock_shortages}

Current Alert Level: {alert_level}

Please review the attached operational report
and take appropriate corrective actions.

This report uses synthetic demonstration data.
All operational decisions require human approval.

Best regards,
OpsGuard AI
Industrial Operations Intelligence
    """)

    # 7. Attach PDF report
    message.add_attachment(
        pdf_report,
        maintype="application",
        subtype="pdf",
        filename="OpsGuard_Operational_Report.pdf"
    )

    # 8. Establish secure SMTP connection
    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        smtp_host,
        smtp_port,
        context=context,
        timeout=30
    ) as server:

        server.login(sender, password)
        server.send_message(message)

    print("Email sent successfully!")

    return True


# 9. Terminal testing
if __name__ == "__main__":

    print("=== OPSGUARD AI EMAIL SERVICE ===")

    try:

        send_operational_alert()

    except Exception as error:

        print("Email failed:", error)
