
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from data_loader import load_data


def generate_pdf_report(
    orders, inventory, recommendations=""
):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=42,
        bottomMargin=42,
        title="OpsGuard AI - Operational Report"
    )

    styles = getSampleStyleSheet()
    story = []

    # Create text paragraphs
    def paragraph(text, style="BodyText"):
        return Paragraph(
            escape(str(text)),
            styles[style]
        )

    # Create report tables
    def add_table(headers, rows, widths):

        data = [[paragraph(h) for h in headers]]

        data += [
            [paragraph(v) for v in row]
            for row in rows
        ]

        table = Table(
            data,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(TableStyle([
            (
                "BACKGROUND", (0, 0), (-1, 0),
                colors.HexColor("#DBEAFE")
            ),
            (
                "ROWBACKGROUNDS", (0, 1), (-1, -1),
                [colors.white, colors.HexColor("#F1F5F9")]
            ),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
        ]))

        story.append(table)
        story.append(Spacer(1, 12))

    # 1. Report header
    _, _, settings = load_data()

    config = dict(zip(
        settings["parameter"],
        settings["value"]
    ))

    demo_date = str(config["demo_date"])[:10]

    story.append(paragraph("OpsGuard AI", "Title"))

    story.append(paragraph(
        "Daily Operational Report", "Heading2"
    ))

    story.append(paragraph(
        f"Analysis date: {demo_date} | Synthetic demo data"
    ))

    story.append(Spacer(1, 12))

    # 2. Executive summary
    story.append(paragraph(
        "1. Executive Summary", "Heading2"
    ))

    add_table(
        ["Operational KPI", "Total"],
        [
            ["Active orders", len(orders)],
            [
                "Overdue orders",
                int((orders["days_remaining"] < 0).sum())
            ],
            [
                "High-risk orders",
                int((orders["risk_level"] == "HIGH").sum())
            ],
            [
                "Products with stock shortages",
                int((inventory["shortage"] > 0).sum())
            ],
        ],
        [360, 140]
    )

    # 3. Critical orders
    story.append(paragraph(
        "2. Critical Orders", "Heading2"
    ))

    critical = orders[
        orders["risk_level"] == "HIGH"
    ].sort_values("days_remaining")

    if critical.empty:
        story.append(paragraph(
            "No high-risk orders detected."
        ))

    else:
        add_table(
            [
                "Order ID", "Customer", "Product",
                "Days left", "Risk"
            ],
            [
                [
                    r.order_id,
                    r.customer,
                    r.product,
                    r.days_remaining,
                    r.risk_level
                ]
                for r in critical.itertuples(index=False)
            ],
            [80, 100, 160, 80, 80]
        )

    # 4. Inventory shortages
    story.append(paragraph(
        "3. Inventory Shortages", "Heading2"
    ))

    shortages = inventory[
        inventory["shortage"] > 0
    ].sort_values("shortage", ascending=False)

    if shortages.empty:
        story.append(paragraph(
            "No stock shortages detected."
        ))

    else:
        add_table(
            ["Product", "Stock", "Demand", "Shortage"],
            [
                [
                    r.product,
                    r.stock_available,
                    r.open_demand,
                    r.shortage
                ]
                for r in shortages.itertuples(index=False)
            ],
            [230, 90, 90, 90]
        )

    # 5. AI recommendations
    story.append(paragraph(
        "4. AI Recommendations", "Heading2"
    ))

    if recommendations:

        for line in recommendations.splitlines():

            if line.strip():
                story.append(paragraph(
                    line.strip()
                    .lstrip("# ")
                    .replace("**", "")
                ))

    else:
        story.append(paragraph(
            "AI recommendations were not included."
        ))

    # 6. Disclaimer
    story.append(Spacer(1, 12))

    story.append(paragraph(
        "For management review only. "
        "All data is simulated. "
        "AI recommendations require human approval."
    ))

    # 7. Generate PDF
    doc.build(story)

    return buffer.getvalue()
