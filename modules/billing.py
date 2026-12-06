import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date, timedelta
from database.db import fetch_all, execute_query


def show_billing():

    st.title("Billing Management")

    st.caption(
        "Manage customer billing, invoice generation, tax calculations "
        "and billing performance."
    )

    st.divider()

    # --------------------------------------------------
    # FETCH DATA
    # --------------------------------------------------

    customers = fetch_all("""
        SELECT
            id,
            customer_code,
            customer_name,
            email
        FROM customers
        WHERE status = 'Active'
        ORDER BY customer_name
    """)

    invoices = fetch_all("""
        SELECT
            ci.id,
            ci.invoice_number,
            c.customer_code,
            c.customer_name,
            ci.invoice_date,
            ci.due_date,
            ci.amount,
            ci.status
        FROM customer_invoices ci
        JOIN customers c
            ON ci.customer_id = c.id
        ORDER BY ci.id DESC
    """)

    invoice_df = pd.DataFrame(invoices) if invoices else pd.DataFrame()

    # --------------------------------------------------
    # KPI CALCULATIONS
    # --------------------------------------------------

    total_bills = len(invoices)

    total_billed = sum(
        float(row["amount"]) for row in invoices
    )

    pending_amount = sum(
        float(row["amount"])
        for row in invoices
        if row["status"] != "Paid"
    )

    paid_amount = sum(
        float(row["amount"])
        for row in invoices
        if row["status"] == "Paid"
    )

    pending_count = sum(
        1 for row in invoices
        if row["status"] != "Paid"
    )

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Bills",
        total_bills
    )

    col2.metric(
        "Total Billed",
        f"₹{total_billed:,.2f}"
    )

    col3.metric(
        "Outstanding",
        f"₹{pending_amount:,.2f}"
    )

    col4.metric(
        "Payments Received",
        f"₹{paid_amount:,.2f}"
    )

    col5.metric(
        "Pending Bills",
        pending_count
    )

    st.divider()

    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "Generate Bill",
        "Billing Register",
        "Billing Analytics",
        "Billing Status"
    ])

    # ==================================================
    # TAB 1: GENERATE BILL
    # ==================================================

    with tab1:

        st.subheader("Create Customer Invoice")

        if not customers:

            st.warning(
                "No active customers found. "
                "Register customers in Accounts Receivable first."
            )

        else:

            customer_options = {
                f'{customer["customer_code"]} - '
                f'{customer["customer_name"]}':
                customer["id"]
                for customer in customers
            }

            with st.form("billing_invoice_form"):

                selected_customer = st.selectbox(
                    "Select Customer",
                    list(customer_options.keys())
                )

                invoice_number = st.text_input(
                    "Billing Document Number",
                    placeholder="BILL-001"
                )

                description = st.text_input(
                    "Description",
                    placeholder="Product or service description"
                )

                col1, col2 = st.columns(2)

                with col1:

                    billing_date = st.date_input(
                        "Billing Date",
                        value=date.today()
                    )

                with col2:

                    due_date = st.date_input(
                        "Due Date",
                        value=date.today() + timedelta(days=30)
                    )

                st.markdown("### Billing Amount")

                col3, col4 = st.columns(2)

                with col3:

                    base_amount = st.number_input(
                        "Base Amount (INR)",
                        min_value=0.01,
                        value=10000.00,
                        step=500.00
                    )

                with col4:

                    tax_rate = st.number_input(
                        "GST Rate (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=18.0,
                        step=0.5
                    )

                tax_amount = round(
                    base_amount * tax_rate / 100,
                    2
                )

                total_amount = round(
                    base_amount + tax_amount,
                    2
                )

                st.divider()

                st.markdown("### Invoice Summary")

                summary1, summary2, summary3 = st.columns(3)

                summary1.metric(
                    "Base Amount",
                    f"₹{base_amount:,.2f}"
                )

                summary2.metric(
                    "GST Amount",
                    f"₹{tax_amount:,.2f}"
                )

                summary3.metric(
                    "Invoice Total",
                    f"₹{total_amount:,.2f}"
                )

                submitted = st.form_submit_button(
                    "Generate Customer Bill",
                    width="stretch"
                )

                if submitted:

                    customer_id = customer_options[selected_customer]

                    if not invoice_number.strip():

                        st.error(
                            "Billing document number is required."
                        )

                    elif not description.strip():

                        st.error(
                            "Please enter a billing description."
                        )

                    elif due_date < billing_date:

                        st.error(
                            "Due date cannot be earlier than billing date."
                        )

                    else:

                        try:

                            execute_query(
                                """
                                INSERT INTO customer_invoices
                                (
                                    invoice_number,
                                    customer_id,
                                    invoice_date,
                                    due_date,
                                    amount,
                                    status
                                )
                                VALUES (?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    invoice_number.strip().upper(),
                                    customer_id,
                                    billing_date.isoformat(),
                                    due_date.isoformat(),
                                    total_amount,
                                    "Pending"
                                )
                            )

                            st.success(
                                "Customer bill generated successfully."
                            )

                            st.info(
                                f"Invoice Total: ₹{total_amount:,.2f}"
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Billing failed. Check duplicate invoice number: {error}"
                            )

    # ==================================================
    # TAB 2: BILLING REGISTER
    # ==================================================

    with tab2:

        st.subheader("Customer Billing Register")

        if not invoice_df.empty:

            search = st.text_input(
                "Search invoice or customer"
            )

            filtered_df = invoice_df.copy()

            if search.strip():

                filtered_df = filtered_df[
                    filtered_df["invoice_number"].astype(str).str.contains(
                        search,
                        case=False,
                        na=False
                    )
                    |
                    filtered_df["customer_name"].astype(str).str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ]

            st.dataframe(
                filtered_df,
                width="stretch",
                hide_index=True
            )

            csv_data = filtered_df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download Billing Register CSV",
                data=csv_data,
                file_name="financeflow_billing_register.csv",
                mime="text/csv",
                width="stretch"
            )

        else:

            st.info(
                "No billing records found. Generate your first bill."
            )

    # ==================================================
    # TAB 3: BILLING ANALYTICS
    # ==================================================

    with tab3:

        st.subheader("Billing Performance Analytics")

        if not invoice_df.empty:

            analytics_df = invoice_df.copy()

            analytics_df["amount"] = pd.to_numeric(
                analytics_df["amount"],
                errors="coerce"
            ).fillna(0)

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("### Billing by Customer")

                customer_summary = analytics_df.groupby(
                    "customer_name",
                    as_index=False
                )["amount"].sum()

                fig1 = px.bar(
                    customer_summary,
                    x="customer_name",
                    y="amount",
                    title="Customer-wise Billing",
                    text_auto=".2s"
                )

                fig1.update_layout(
                    template="plotly_white",
                    xaxis_title="Customer",
                    yaxis_title="Billing Amount (INR)"
                )

                st.plotly_chart(
                    fig1,
                    width="stretch"
                )

            with col2:

                st.markdown("### Billing Status Distribution")

                status_summary = analytics_df.groupby(
                    "status",
                    as_index=False
                ).size()

                fig2 = px.pie(
                    status_summary,
                    names="status",
                    values="size",
                    hole=0.55,
                    title="Invoice Status"
                )

                fig2.update_layout(
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig2,
                    width="stretch"
                )

            st.markdown("### Billing Summary")

            monthly_df = analytics_df.copy()

            monthly_df["invoice_date"] = pd.to_datetime(
                monthly_df["invoice_date"],
                errors="coerce"
            )

            monthly_df["Month"] = monthly_df[
                "invoice_date"
            ].dt.strftime("%Y-%m")

            monthly_summary = monthly_df.groupby(
                "Month",
                as_index=False
            )["amount"].sum()

            fig3 = px.line(
                monthly_summary,
                x="Month",
                y="amount",
                markers=True,
                title="Monthly Billing Trend"
            )

            fig3.update_layout(
                template="plotly_white",
                xaxis_title="Month",
                yaxis_title="Billing Amount (INR)"
            )

            st.plotly_chart(
                fig3,
                width="stretch"
            )

        else:

            st.info(
                "Billing analytics will appear after invoices are generated."
            )

    # ==================================================
    # TAB 4: BILLING STATUS
    # ==================================================

    with tab4:

        st.subheader("Billing Status Management")

        if not invoices:

            st.info("No billing records available.")

        else:

            pending_invoices = [
                row for row in invoices
                if row["status"] == "Pending"
            ]

            if pending_invoices:

                invoice_options = {
                    f'{row["invoice_number"]} - '
                    f'{row["customer_name"]}':
                    row["id"]
                    for row in pending_invoices
                }

                with st.form("billing_status_form"):

                    selected_invoice = st.selectbox(
                        "Select Invoice",
                        list(invoice_options.keys())
                    )

                    new_status = st.selectbox(
                        "Update Billing Status",
                        ["Approved", "On Hold"]
                    )

                    update = st.form_submit_button(
                        "Update Status",
                        width="stretch"
                    )

                    if update:

                        execute_query(
                            """
                            UPDATE customer_invoices
                            SET status = ?
                            WHERE id = ?
                            """,
                            (
                                new_status,
                                invoice_options[selected_invoice]
                            )
                        )

                        st.success(
                            "Billing status updated successfully."
                        )

                        st.rerun()

            else:

                st.success(
                    "No pending invoices available for status updates."
                )

            st.markdown("### Current Billing Status")

            st.dataframe(
                pd.DataFrame(invoices),
                width="stretch",
                hide_index=True
            )