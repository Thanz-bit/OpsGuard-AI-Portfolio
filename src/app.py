import streamlit as st
import plotly.express as px
import os
import pandas as pd
from risk_engine import analyze_risks
from ai_agent import ask_agent
from report_generator import generate_pdf_report
from email_service import send_operational_alert
from pathlib import Path
from alert_history import get_alert_history
from data_loader import load_data

# 1. Page configuration
st.set_page_config(
    page_title="OpsGuard AI",
    page_icon="🛡️",
    layout="wide"
)

# Load custom stylesheet
CSS_PATH = Path(__file__).parent / "styles.css"

st.markdown(
    f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True
)

# 2. Load operational data
orders, inventory = analyze_risks()

_, _, settings = load_data()

config = dict(zip(
    settings["parameter"],
    settings["value"]
))

analysis_date = str(config["demo_date"])[:10]



# 3. Sidebar navigation
if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"


def navigate(target):
    st.session_state.current_page = target


with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            <div class="brand-symbol">
                <svg viewBox="0 0 24 24" width="23"
                     height="23" fill="none"
                     stroke="white" stroke-width="1.8">
                    <path d="M12 3L20 6V12C20 17 12 21 12 21
                             C12 21 4 17 4 12V6Z"/>
                    <path d="M8 12L11 15L16 9"/>
                </svg>
            </div>
            <div>
                <div class="brand-name">OpsGuard AI</div>
                <div class="brand-subtitle">
                    Operations Intelligence
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("WORKSPACE")

    navigation = {
        "Overview": (
            "Dashboard",
            ":material/dashboard:"
        ),
        "Order Management": (
            "Order Monitoring",
            ":material/receipt_long:"
        ),
        "Inventory": (
            "Inventory Monitoring",
            ":material/inventory_2:"
        ),
        "AI Assistant": (
            "AI Assistant",
            ":material/smart_toy:"
        ),
        "Reports": (
            "Reports",
            ":material/description:"
        ),
        "Risk Alerts": (
            "Risk Alerts",
            ":material/notifications:"
        ),
        "Alert History": (
            "Alert History",
            ":material/history:"
        )
    }

    for label, (target, icon) in navigation.items():

        st.button(
            label,
            icon=icon,
            key=f"nav_{target}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.current_page == target
                else "secondary"
            ),
            on_click=navigate,
            args=(target,)
        )

    st.divider()

    st.caption("DEMO ENVIRONMENT")
    st.caption("Synthetic operational data")
    st.caption("Version 1.0")


page = st.session_state.current_page




# 4. Operations overview
if page == "Dashboard":

    st.caption("WORKSPACE / OVERVIEW")

    st.title("Operations Overview")

    st.caption(
        "Monitor operational performance, "
        "inventory and critical risks."
    )

    st.caption(
        f"Analysis date: {analysis_date} | Demo dataset"
    )

    # Key performance indicators
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Active Orders",
        len(orders)
    )

    col2.metric(
        "Overdue Orders",
        int((orders["days_remaining"] < 0).sum())
    )

    col3.metric(
        "High Risk Orders",
        int((orders["risk_level"] == "HIGH").sum())
    )

    col4.metric(
        "Stock Shortages",
        int((inventory["shortage"] > 0).sum())
    )

    
    # Analysis panels
    left, right = st.columns([1, 1.3])

    with left:

        with st.container(border=True):

            st.subheader("Order Risk Distribution")

            risk_counts = (
                orders["risk_level"]
                .value_counts()
                .reindex(
                    ["HIGH", "MEDIUM", "LOW"],
                    fill_value=0
                )
                .rename_axis("Risk")
                .reset_index(name="Orders")
            )

            fig = px.bar(
                risk_counts,
                x="Orders",
                y="Risk",
                orientation="h",
                color="Risk",
                text="Orders",
                color_discrete_map={
                    "HIGH": "#DC2626",
                    "MEDIUM": "#D97706",
                    "LOW": "#16A34A"
                }
            )

            fig.update_layout(
                height=220,
                showlegend=False,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                margin=dict(l=10, r=20, t=10, b=10),
                xaxis_title=None,
                yaxis_title=None,
                bargap=0.55
            )

            fig.update_yaxes(
                categoryorder="array",
                categoryarray=["HIGH", "MEDIUM", "LOW"],
                autorange="reversed"
            )

            fig.update_xaxes(
                showgrid=True,
                gridcolor="#F1F5F9",
                dtick=1
            )

            fig.update_traces(
                textangle=0,
                textposition="auto"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with right:

        with st.container(border=True):

            st.subheader("Inventory Shortages")

            shortages = inventory[
                inventory["shortage"] > 0
            ].sort_values(
                "shortage",
                ascending=False
            )

            if shortages.empty:

                st.success("No stock shortages.")

            else:

                fig = px.bar(
                    shortages,
                    x="shortage",
                    y="product",
                    orientation="h",
                    text="shortage",
                    color_discrete_sequence=["#DC2626"]
                )

                fig.update_layout(
                    height=220,
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    margin=dict(l=10, r=20, t=10, b=10),
                    xaxis_title="Shortage (units)",
                    yaxis_title=None,
                    bargap=0.55
                )

                fig.update_yaxes(
                    autorange="reversed"
                )

                fig.update_traces(
                    textangle=0,
                    textposition="outside",
                    textfont_size=12,
                    cliponaxis=False
                )

                fig.update_xaxes(
                    gridcolor="#F1F5F9",
                    range=[
                        0,
                        float(shortages["shortage"].max()) * 1.2
                    ]
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


    # Critical order table
    st.subheader("Critical Orders")

    st.caption(
        "High-risk orders requiring immediate review."
    )

    critical = orders[
        orders["risk_level"] == "HIGH"
    ].sort_values("days_remaining")

    table = critical[[
        "order_id",
        "customer",
        "product",
        "days_remaining",
        "risk_level"
    ]].rename(columns={
        "order_id": "Order ID",
        "customer": "Customer",
        "product": "Product",
        "days_remaining": "Days Left",
        "risk_level": "Risk Level"
    })

    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True
    )



# 5. Order Management
elif page == "Order Monitoring":

    st.caption("WORKSPACE / ORDER MANAGEMENT")

    st.title("Order Management")

    st.caption(
        "Monitor active orders and identify delivery risks."
    )

    # KPI summary
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Active Orders",
        len(orders)
    )

    col2.metric(
        "High Risk",
        int((orders["risk_level"] == "HIGH").sum())
    )

    col3.metric(
        "Overdue",
        int((orders["days_remaining"] < 0).sum())
    )

    st.subheader("Order Directory")

    # Search and filters
    search_col, risk_col, status_col = st.columns(
        [2, 1, 1]
    )

    with search_col:

        search = st.text_input(
            "Search Orders",
            placeholder="Order ID, customer or product"
        )

    with risk_col:

        selected_risk = st.selectbox(
            "Risk Level",
            ["All", "HIGH", "MEDIUM", "LOW"]
        )

    with status_col:

        statuses = ["All"] + sorted(
            orders["status"].dropna().unique().tolist()
        )

        selected_status = st.selectbox(
            "Order Status",
            statuses
        )

    # Copy data before filtering
    filtered = orders.copy()

    # Search functionality
    if search.strip():

        query = search.strip()

        filtered = filtered[
            filtered["order_id"].astype(str).str.contains(
                query, case=False, regex=False, na=False
            )
            | filtered["customer"].astype(str).str.contains(
                query, case=False, regex=False, na=False
            )
            | filtered["product"].astype(str).str.contains(
                query, case=False, regex=False, na=False
            )
        ]

    # Risk filter
    if selected_risk != "All":

        filtered = filtered[
            filtered["risk_level"] == selected_risk
        ]

    # Status filter
    if selected_status != "All":

        filtered = filtered[
            filtered["status"] == selected_status
        ]

    # Sort by risk priority
    filtered = filtered.copy()

    filtered["priority"] = filtered["risk_level"].map({
        "HIGH": 1,
        "MEDIUM": 2,
        "LOW": 3
    })

    filtered = filtered.sort_values(
        ["priority", "days_remaining"]
    )

    st.caption(
        f"Showing {len(filtered)} of {len(orders)} orders"
    )

    # Prepare display table
    table = filtered[[
        "order_id",
        "customer",
        "product",
        "quantity",
        "status",
        "days_remaining",
        "risk_level"
    ]].rename(columns={
        "order_id": "Order ID",
        "customer": "Customer",
        "product": "Product",
        "quantity": "Quantity",
        "status": "Status",
        "days_remaining": "Days Left",
        "risk_level": "Risk Level"
    })

    # Risk color formatting
    def risk_style(value):

        colors = {
            "HIGH": (
                "color: #B91C1C; "
                "background-color: #FEF2F2;"
            ),
            "MEDIUM": (
                "color: #B45309; "
                "background-color: #FFFBEB;"
            ),
            "LOW": (
                "color: #15803D; "
                "background-color: #F0FDF4;"
            )
        }

        return colors.get(value, "")

    if table.empty:

        st.info("No matching orders found.")

    else:

        styled_table = table.style.map(
            risk_style,
            subset=["Risk Level"]
        )

        st.dataframe(
            styled_table,
            use_container_width=True,
            hide_index=True
        )

    # Export filtered data
    st.download_button(
        label="Export Orders (CSV)",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="OpsGuard_Orders.csv",
        mime="text/csv"
    )



# 6. Inventory Management
elif page == "Inventory Monitoring":

    st.caption("WORKSPACE / INVENTORY")

    st.title("Inventory Management")

    st.caption(
        "Monitor stock availability and "
        "replenishment requirements."
    )

    # KPI summary
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Products",
        len(inventory)
    )

    col2.metric(
        "Stock Shortages",
        int((inventory["shortage"] > 0).sum())
    )

    col3.metric(
        "Units Short",
        int(inventory["shortage"].sum())
    )

    # Prepare inventory data
    filtered = inventory.copy()

    filtered["stock_status"] = "HEALTHY"

    filtered.loc[
        filtered["low_stock"],
        "stock_status"
    ] = "LOW STOCK"

    filtered.loc[
        filtered["shortage"] > 0,
        "stock_status"
    ] = "SHORTAGE"

    st.subheader("Inventory Directory")

    # Search and filter
    search_col, filter_col = st.columns([2, 1])

    with search_col:

        search = st.text_input(
            "Search Products",
            placeholder="SKU or product name"
        )

    with filter_col:

        stock_filter = st.selectbox(
            "Stock Condition",
            [
                "All",
                "SHORTAGE",
                "LOW STOCK",
                "HEALTHY"
            ]
        )

    # Search functionality
    if search.strip():

        query = search.strip()

        filtered = filtered[
            filtered["sku"].astype(str).str.contains(
                query,
                case=False,
                regex=False,
                na=False
            )
            | filtered["product"].astype(str).str.contains(
                query,
                case=False,
                regex=False,
                na=False
            )
        ]

    # Stock condition filter
    if stock_filter != "All":

        filtered = filtered[
            filtered["stock_status"] == stock_filter
        ]

    # Sort by inventory priority
    filtered = filtered.copy()

    filtered["priority"] = filtered[
        "stock_status"
    ].map({
        "SHORTAGE": 1,
        "LOW STOCK": 2,
        "HEALTHY": 3
    })

    filtered = filtered.sort_values(
        ["priority", "shortage"],
        ascending=[True, False]
    )

    st.caption(
        f"Showing {len(filtered)} "
        f"of {len(inventory)} products"
    )

    # Display inventory table
    table = filtered[[
        "sku",
        "product",
        "stock_available",
        "minimum_stock",
        "open_demand",
        "shortage",
        "stock_status"
    ]].rename(columns={
        "sku": "SKU",
        "product": "Product",
        "stock_available": "Available Stock",
        "minimum_stock": "Minimum Stock",
        "open_demand": "Open Demand",
        "shortage": "Shortage",
        "stock_status": "Status"
    })

    # Stock status formatting
    def stock_style(value):

        colors = {
            "SHORTAGE": (
                "color: #B91C1C; "
                "background-color: #FEF2F2;"
            ),
            "LOW STOCK": (
                "color: #B45309; "
                "background-color: #FFFBEB;"
            ),
            "HEALTHY": (
                "color: #15803D; "
                "background-color: #F0FDF4;"
            )
        }

        return colors.get(value, "")

    if table.empty:

        st.info("No matching products found.")

    else:

        styled_table = table.style.map(
            stock_style,
            subset=["Status"]
        )

        st.dataframe(
            styled_table,
            use_container_width=True,
            hide_index=True
        )

    # Export inventory data
    st.download_button(
        label="Export Inventory (CSV)",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="OpsGuard_Inventory.csv",
        mime="text/csv"
    )

    # Stock vs demand chart
    with st.container(border=True):

        st.subheader("Stock vs. Demand")

        st.caption(
            "Available inventory compared with "
            "open order requirements."
        )

        if not table.empty:

            fig = px.bar(
                table,
                x=["Available Stock", "Open Demand"],
                y="Product",
                orientation="h",
                barmode="group",
                color_discrete_sequence=[
                    "#2563EB",
                    "#94A3B8"
                ],
                labels={
                    "value": "Quantity",
                    "variable": ""
                }
            )

            fig.update_layout(
                height=max(240, len(table) * 45),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                margin=dict(
                    l=10, r=20, t=15, b=15
                ),
                xaxis_title="Quantity (units)",
                yaxis_title=None,
                legend=dict(
                    orientation="h",
                    y=1.12,
                    x=0
                ),
                bargap=0.3
            )

            fig.update_yaxes(
                categoryorder="array",
                categoryarray=table["Product"].tolist(),
                autorange="reversed"
            )

            fig.update_xaxes(
                gridcolor="#E2E8F0"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.caption("No data to visualize.")





# 7. AI Operations Assistant
elif page == "AI Assistant":

    st.caption("WORKSPACE / AI ASSISTANT")

    # Page header
    header_col, action_col = st.columns([4, 1])

    with header_col:
        st.title("AI Operations Assistant")

        st.caption(
            "Operational analysis and decision support."
        )

    # Initialize conversation
    if "ai_messages" not in st.session_state:
        st.session_state.ai_messages = []

    with action_col:
        if st.button(
            "Clear Chat",
            use_container_width=True
        ):
            st.session_state.ai_messages = []

    st.caption(
        "Google Gemini · 4 operational tools "
        "· Read-only access"
    )

    st.divider()

    # Display completed tool calls
    def show_activity(activity):

        with st.expander(
            f"Agent Activity ({len(activity)} tool calls)",
            expanded=False
        ):

            if activity:

                for name in activity:

                    st.markdown(
                        f":green[✓] `{name}()` — Completed"
                    )

            else:

                st.caption(
                    "No completed tool calls."
                )

    # Suggested questions
    selected_question = None

    if not st.session_state.ai_messages:

        st.subheader("How can I help?")

        st.caption(
            "Ask a question or select an "
            "operational analysis below."
        )

        suggestions = [
            (
                "Operational overview",
                "Summarize current operational risks."
            ),
            (
                "Critical orders",
                "Which orders require immediate attention?"
            ),
            (
                "Inventory shortages",
                "Which products should we restock first?"
            ),
            (
                "Action plan",
                "Create a prioritized operational action plan."
            )
        ]

        cols = st.columns(2)

        for index, (label, prompt) in enumerate(suggestions):

            with cols[index % 2]:

                if st.button(
                    label,
                    key=f"suggestion_{index}",
                    use_container_width=True
                ):

                    selected_question = prompt

    # Conversation history
    for message in st.session_state.ai_messages:

        avatar = (
            ":material/shield:"
            if message["role"] == "assistant"
            else ":material/person:"
        )

        with st.chat_message(
            message["role"],
            avatar=avatar
        ):

            if "tools" in message:

                show_activity(message["tools"])

            st.markdown(message["content"])

    # Chat input
    user_input = st.chat_input(
        "Ask about orders, inventory or operational risks..."
    )

    question = user_input or selected_question

    # Process user question
    if question:

        with st.chat_message(
            "user",
            avatar=":material/person:"
        ):

            st.write(question)

        with st.chat_message(
            "assistant",
            avatar=":material/shield:"
        ):

            activity = []

            with st.spinner(
                "Analyzing operational data..."
            ):

                try:

                    answer = ask_agent(
                        question,
                        st.session_state.ai_messages,
                        activity
                    )

                    show_activity(activity)

                    st.markdown(answer)

                    st.session_state.ai_messages.append({
                        "role": "user",
                        "content": question
                    })

                    st.session_state.ai_messages.append({
                        "role": "assistant",
                        "content": answer,
                        "tools": activity.copy()
                    })

                except Exception:

                    show_activity(activity)

                    st.error(
                        "Unable to complete the analysis. "
                        "Check your API configuration or quota "
                        "and try again."
                    )

    st.caption(
        "Responses use simulated operational data. "
        "All recommendations require human review."
    )




# 8. Operational Reports
elif page == "Reports":

    st.caption("WORKSPACE / REPORTS")
    st.title("Operational Reports")

    st.caption(
        "Generate operational assessments "
        "for management review."
    )

    # KPI summary
    col1, col2, col3 = st.columns(3)

    col1.metric("Active Orders", len(orders))

    col2.metric(
        "High Risk Orders",
        int((orders["risk_level"] == "HIGH").sum())
    )

    col3.metric(
        "Stock Shortages",
        int((inventory["shortage"] > 0).sum())
    )

    left, right = st.columns([1, 1])

    # Report configuration
    with left:

        with st.container(border=True):

            st.subheader("Report Configuration")

            st.caption("Report Format")
            st.write("PDF Document (.pdf)")

            include_ai = st.checkbox(
                "Include AI Recommendations",
                value=False
            )

            st.caption(
                "AI recommendations use Gemini API quota."
            )

            generate = st.button(
                "Generate Report",
                type="primary",
                use_container_width=True
            )

    # Report content information
    with right:

        with st.container(border=True):

            st.subheader("Report Contents")

            st.markdown("""
- Executive summary
- Operational KPIs
- Critical orders
- Inventory shortages
- Optional AI recommendations
            """)

            st.caption(
                "Source: Current operational dataset."
            )

    # Generate report
    if generate:

        st.session_state.pop("report_pdf", None)
        st.session_state.pop("report_ai_included", None)

        recommendations = ""

        with st.spinner("Preparing operational report..."):

            if include_ai:

                try:

                    recommendations = ask_agent(
                        "Analyze current operational risks. "
                        "Create a concise prioritized action "
                        "plan in English. Use plain text "
                        "and numbered recommendations. "
                        "Do not use tables."
                    )

                except Exception:

                    st.warning(
                        "AI recommendations unavailable. "
                        "Generating a data-only report."
                    )

            try:

                st.session_state.report_pdf = (
                    generate_pdf_report(
                        orders,
                        inventory,
                        recommendations
                    )
                )

                st.session_state.report_ai_included = (
                    bool(recommendations.strip())
                )

            except Exception:

                st.error("Failed to generate report.")

    # Download report
    if "report_pdf" in st.session_state:

        with st.container(border=True):

            st.subheader("Generated Report")

            st.success("Report ready for download.")

            st.write(
                "OpsGuard_Operational_Report.pdf"
            )

            ai_included = st.session_state.get(
                "report_ai_included"
            )

            if ai_included is True:
                st.caption("AI recommendations included.")

            elif ai_included is False:
                st.caption("Data-only operational report.")

            st.download_button(
                label="Download PDF",
                data=st.session_state.report_pdf,
                file_name="OpsGuard_Operational_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    st.caption(
        "Synthetic demonstration data. "
        "All recommendations require management review."
    )




# 9. Operational Risk Alerts
elif page == "Risk Alerts":

    st.caption("WORKSPACE / RISK ALERTS")

    st.title("Operational Risk Alerts")

    st.caption(
        "Review critical risks and notify "
        "operations managers."
    )

    # Calculate risk indicators
    overdue = int(
        (orders["days_remaining"] < 0).sum()
    )

    high_risk = int(
        (orders["risk_level"] == "HIGH").sum()
    )

    shortages = int(
        (inventory["shortage"] > 0).sum()
    )

    # Overall risk status
    if high_risk > 0 or shortages > 0:

        st.error(
            "HIGH RISK - Immediate review required."
        )

    elif (orders["risk_level"] == "MEDIUM").any():

        st.warning(
            "MEDIUM RISK - Monitoring required."
        )

    else:

        st.success(
            "NORMAL - No critical risks detected."
        )

    # KPI summary
    col1, col2, col3 = st.columns(3)

    col1.metric("Overdue Orders", overdue)
    col2.metric("High Risk Orders", high_risk)
    col3.metric("Stock Shortages", shortages)

    # Critical order table
    st.subheader("Critical Orders")

    critical = orders[
        orders["risk_level"] == "HIGH"
    ].sort_values("days_remaining")

    table = critical[[
        "order_id",
        "customer",
        "product",
        "days_remaining",
        "risk_level"
    ]].rename(columns={
        "order_id": "Order ID",
        "customer": "Customer",
        "product": "Product",
        "days_remaining": "Days Left",
        "risk_level": "Risk Level"
    })

    if table.empty:

        st.info("No critical orders detected.")

    else:

        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True
        )

    # Email notification panel
    with st.container(border=True):

        st.subheader("Manual Email Notification")

        recipient = os.getenv("ALERT_RECIPIENT")

        info_col, action_col = st.columns(2)

        with info_col:

            st.caption("Recipient")
            st.write(
                "Configured recipient"
                if recipient
                else "Not configured"
            )

            st.caption("Attachment")
            st.write("OpsGuard_Operational_Report.pdf")

            st.caption(
                "Contains operational KPIs "
                "and risk assessment."
            )

        with action_col:

            st.caption("Delivery Approval")

            confirmed = st.checkbox(
                "I confirm sending this report.",
                key="confirm_alert"
            )

            if st.button(
                "Send Operational Alert",
                type="primary",
                disabled=not confirmed or not recipient,
                use_container_width=True
            ):

                with st.spinner("Sending notification..."):

                    try:

                        send_operational_alert()

                        st.success(
                            "Operational alert sent successfully."
                        )

                    except Exception:

                        st.error(
                            "Email delivery failed. "
                            "Check SMTP configuration."
                        )

        st.caption(
            "Manual delivery is separate from "
            "scheduled n8n notifications."
        )

    # Automation information
    st.subheader("Scheduled Monitoring")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:
            st.caption("Configured schedule")
            st.write("Daily at 08:00 WIB")

        with col2:
            st.caption("Trigger condition")
            st.write("High operational risk")

        st.caption(
            "Powered by n8n and FastAPI. "
            "Scheduled delivery requires both "
            "services to remain running."
        )

    st.caption(
        "All operational decisions require human approval."
    )


# 10. Alert History
elif page == "Alert History":

    st.caption("WORKSPACE / ALERT HISTORY")

    st.title("Alert History")

    st.caption(
        "Monitor automated notification records "
        "and delivery status."
    )

    # Retrieve alert history from SQLite
    records = get_alert_history()

    history = pd.DataFrame(
        records,
        columns=[
            "alert_date",
            "alert_level",
            "status",
            "created_at"
        ]
    )

    # KPI summary
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Alerts",
        len(history)
    )

    col2.metric(
        "Sent",
        int((history["status"] == "SENT").sum())
    )

    col3.metric(
        "Failed",
        int((history["status"] == "FAILED").sum())
    )

    col4.metric(
        "Pending",
        int((history["status"] == "PENDING").sum())
    )

    # Notification records
    with st.container(border=True):

        title_col, refresh_col = st.columns([4, 1])

        with title_col:
            st.subheader("Notification Records")

        with refresh_col:
            st.button(
                "Refresh",
                key="refresh_history",
                use_container_width=True
            )

        # Filter controls
        status_col, risk_col = st.columns(2)

        with status_col:

            status_filter = st.selectbox(
                "Delivery Status",
                ["All", "SENT", "FAILED", "PENDING"]
            )

        with risk_col:

            risk_filter = st.selectbox(
                "Risk Level",
                ["All", "HIGH", "MEDIUM", "NORMAL"]
            )

        # Filter data
        filtered = history.copy()

        if status_filter != "All":

            filtered = filtered[
                filtered["status"] == status_filter
            ]

        if risk_filter != "All":

            filtered = filtered[
                filtered["alert_level"] == risk_filter
            ]

        filtered = filtered.sort_values(
            "created_at",
            ascending=False
        )

        st.caption(
            f"Showing {len(filtered)} "
            f"of {len(history)} records"
        )

        # Format date and time
        filtered = filtered.copy()

        filtered["created_at"] = pd.to_datetime(
            filtered["created_at"],
            errors="coerce",
            utc=True
        ).dt.tz_convert(
            "Asia/Jakarta"
        ).dt.strftime(
            "%d %b %Y, %H:%M:%S WIB"
        )

        # Prepare display table
        table = filtered.rename(columns={
            "alert_date": "Alert Date",
            "alert_level": "Risk Level",
            "status": "Delivery Status",
            "created_at": "Created At"
        })

        # Format delivery status
        def delivery_style(value):

            colors = {
                "SENT": (
                    "color: #15803D; "
                    "background-color: #F0FDF4;"
                ),
                "FAILED": (
                    "color: #B91C1C; "
                    "background-color: #FEF2F2;"
                ),
                "PENDING": (
                    "color: #B45309; "
                    "background-color: #FFFBEB;"
                )
            }

            return colors.get(value, "")

        # Format risk level
        def alert_risk_style(value):

            colors = {
                "HIGH": "color: #B91C1C;",
                "MEDIUM": "color: #B45309;",
                "NORMAL": "color: #15803D;"
            }

            return colors.get(value, "")

        # Display records
        if table.empty:

            st.info("No matching alert records found.")

        else:

            styled_table = (
                table.style
                .map(
                    delivery_style,
                    subset=["Delivery Status"]
                )
                .map(
                    alert_risk_style,
                    subset=["Risk Level"]
                )
            )

            st.dataframe(
                styled_table,
                use_container_width=True,
                hide_index=True
            )

        # Export notification history
        st.download_button(
            label="Export Alert History (CSV)",
            data=table.to_csv(index=False).encode("utf-8"),
            file_name="OpsGuard_Alert_History.csv",
            mime="text/csv",
            disabled=table.empty
        )

    # Automation policy
    st.subheader("Notification Policy")

    with st.container(border=True):

        policy_col, source_col = st.columns(2)

        with policy_col:

            st.caption("Duplicate prevention")
            st.write("One automated alert per day")

            st.caption("Scheduled execution")
            st.write("Daily at 08:00 WIB")

        with source_col:

            st.caption("Storage")
            st.write("SQLite Database")

            st.caption("Notification channel")
            st.write("Email with PDF attachment")

    st.caption(
        "This history records automated API alerts only. "
        "Manual email notifications are not included."
    )



