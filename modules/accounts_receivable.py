import streamlit as st
import pandas as pd
from datetime import date, timedelta

from database.db import fetch_all, execute_query


def show_accounts_receivable():

    st.title("Accounts Receivable")
    st.caption(
        "Manage customers, sales invoices, outstanding receivables "
        "and incoming payments."
    )

    st.divider()

    # --------------------------------------------------
    # FETCH CUSTOMER AND INVOICE DATA
    # --------------------------------------------------

    customers = fetch_all("""
        SELECT
            id,
            customer_code,
            customer_name,
            email,
            opening_balance,
            status
        FROM customers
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
    # SUMMARY CALCULATIONS
    # --------------------------------------------------

    if not invoice_df.empty:

        total_invoices = len(invoice_df)

        outstanding = invoice_df.loc[
            invoice_df["status"] != "Paid",
            "amount"
        ].sum()

        received = invoice_df.loc[
            invoice_df["status"] == "Paid",
            "amount"
        ].sum()

        pending_count = len(
            invoice_df[invoice_df["status"] != "Paid"]
        )

        today = date.today()

        overdue_count = sum(
            1 for row in invoices
            if row["status"] != "Paid"
            and date.fromisoformat(row["due_date"]) < today
        )

    else:

        total_invoices = 0
        outstanding = 0
        received = 0
        pending_count = 0
        overdue_count = 0

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Invoices",
        total_invoices
    )

    col2.metric(
        "Pending Invoices",
        pending_count
    )

    col3.metric(
        "Outstanding AR",
        f"₹{outstanding:,.2f}"
    )

    col4.metric(
        "Payments Received",
        f"₹{received:,.2f}"
    )

    col5.metric(
        "Overdue Invoices",
        overdue_count
    )

    st.divider()

    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "Customer Registration",
        "Create Invoice",
        "Invoice Register",
        "Payment Receipts"
    ])

    # ==================================================
    # TAB 1: CUSTOMER REGISTRATION
    # ==================================================

    with tab1:

        st.subheader("Register New Customer")

        with st.form("ar_customer_registration"):

            col1, col2 = st.columns(2)

            with col1:

                customer_code = st.text_input(
                    "Customer Code",
                    placeholder="CUS001"
                )

                customer_name = st.text_input(
                    "Customer Name"
                )

            with col2:

                customer_email = st.text_input(
                    "Customer Email"
                )

                opening_balance = st.number_input(
                    "Opening Balance (INR)",
                    min_value=0.0,
                    value=0.0,
                    step=500.0
                )

            submitted = st.form_submit_button(
                "Register Customer",
                width="stretch"
            )

            if submitted:

                if not customer_code.strip():
                    st.error("Customer code is required.")

                elif not customer_name.strip():
                    st.error("Customer name is required.")

                else:

                    try:

                        execute_query(
                            """
                            INSERT INTO customers
                            (
                                customer_code,
                                customer_name,
                                email,
                                opening_balance,
                                status
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                customer_code.strip().upper(),
                                customer_name.strip(),
                                customer_email.strip(),
                                round(opening_balance, 2),
                                "Active"
                            )
                        )

                        st.success(
                            "Customer registered successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Customer registration failed: {error}"
                        )

        st.markdown("### Customer Master")

        if customers:

            st.dataframe(
                pd.DataFrame(customers),
                width="stretch",
                hide_index=True
            )

        else:

            st.info("No customers registered yet.")

    # ==================================================
    # TAB 2: CREATE CUSTOMER INVOICE
    # ==================================================

    with tab2:

        st.subheader("Create Sales Invoice")

        active_customers = [
            customer for customer in customers
            if customer["status"] == "Active"
        ]

        if not active_customers:

            st.warning(
                "Register an active customer before creating an invoice."
            )

        else:

            customer_options = {
                f'{customer["customer_code"]} - '
                f'{customer["customer_name"]}':
                customer["id"]
                for customer in active_customers
            }

            with st.form("ar_invoice_creation"):

                selected_customer = st.selectbox(
                    "Select Customer",
                    list(customer_options.keys())
                )

                invoice_number = st.text_input(
                    "Invoice Number",
                    placeholder="INV-001"
                )

                col1, col2 = st.columns(2)

                with col1:

                    invoice_date = st.date_input(
                        "Invoice Date",
                        value=date.today()
                    )

                with col2:

                    due_date = st.date_input(
                        "Due Date",
                        value=date.today() + timedelta(days=30)
                    )

                invoice_amount = st.number_input(
                    "Invoice Amount (INR)",
                    min_value=0.01,
                    value=15000.00,
                    step=500.00
                )

                submitted = st.form_submit_button(
                    "Create Invoice",
                    width="stretch"
                )

                if submitted:

                    customer_id = customer_options[selected_customer]

                    if not invoice_number.strip():

                        st.error("Invoice number is required.")

                    elif due_date < invoice_date:

                        st.error(
                            "Due date cannot be earlier than invoice date."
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
                                    invoice_date.isoformat(),
                                    due_date.isoformat(),
                                    round(invoice_amount, 2),
                                    "Pending"
                                )
                            )

                            st.success(
                                "Customer invoice created successfully."
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Invoice creation failed. "
                                f"Check whether the invoice number already exists: {error}"
                            )

    # ==================================================
    # TAB 3: INVOICE REGISTER AND AGEING
    # ==================================================

    with tab3:

        st.subheader("Customer Invoice Register")

        if not invoice_df.empty:

            display_df = invoice_df.copy()

            display_df["due_date"] = pd.to_datetime(
                display_df["due_date"],
                errors="coerce"
            )

            today = pd.Timestamp(date.today())

            display_df["Days Overdue"] = (
                today - display_df["due_date"]
            ).dt.days.clip(lower=0)

            display_df.loc[
                display_df["status"] == "Paid",
                "Days Overdue"
            ] = 0

            st.dataframe(
                display_df,
                width="stretch",
                hide_index=True
            )

            st.markdown("### Invoice Status")

            invoice_options = {
                f'{row["invoice_number"]} - {row["customer_name"]}':
                row["id"]
                for row in invoices
                if row["status"] == "Pending"
            }

            if invoice_options:

                with st.form("ar_invoice_status"):

                    selected_invoice = st.selectbox(
                        "Select Invoice",
                        list(invoice_options.keys())
                    )

                    new_status = st.selectbox(
                        "Update Status",
                        ["Approved", "On Hold"]
                    )

                    update = st.form_submit_button(
                        "Update Invoice Status",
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

                        st.success("Invoice status updated.")

                        st.rerun()

            st.markdown("### Receivables Ageing")

            ageing_df = display_df[
                display_df["status"] != "Paid"
            ].copy()

            if not ageing_df.empty:

                ageing_df["Ageing Category"] = ageing_df[
                    "Days Overdue"
                ].apply(
                    lambda days:
                    "Not Due" if days == 0
                    else "1-30 Days" if days <= 30
                    else "31-60 Days" if days <= 60
                    else "61-90 Days" if days <= 90
                    else "Above 90 Days"
                )

                ageing_summary = ageing_df.groupby(
                    "Ageing Category",
                    as_index=False
                )["amount"].sum()

                ageing_summary.columns = [
                    "Ageing Category",
                    "Outstanding Amount (INR)"
                ]

                st.dataframe(
                    ageing_summary,
                    width="stretch",
                    hide_index=True
                )

            else:

                st.success("No outstanding receivables.")

        else:

            st.info("No customer invoices available.")

    # ==================================================
    # TAB 4: PAYMENT RECEIPTS
    # ==================================================

    with tab4:

        st.subheader("Record Customer Payment")

        unpaid_invoices = [
            row for row in invoices
            if row["status"] != "Paid"
        ]

        if unpaid_invoices:

            payment_options = {
                f'{row["invoice_number"]} - '
                f'{row["customer_name"]} - '
                f'₹{row["amount"]:,.2f}':
                row
                for row in unpaid_invoices
            }

            with st.form("ar_payment_receipt"):

                selected_payment = st.selectbox(
                    "Select Invoice",
                    list(payment_options.keys())
                )

                payment_date = st.date_input(
                    "Payment Date",
                    value=date.today()
                )

                submitted = st.form_submit_button(
                    "Record Full Payment",
                    width="stretch"
                )

                if submitted:

                    selected_row = payment_options[selected_payment]

                    try:

                        payment_reference = (
                            "AR-"
                            + str(selected_row["id"])
                            + "-"
                            + date.today().strftime("%Y%m%d")
                        )

                        execute_query(
                            """
                            INSERT INTO payments
                            (
                                payment_reference,
                                payment_type,
                                related_invoice_id,
                                payment_date,
                                amount,
                                status
                            )
                            VALUES (?, ?, ?, ?, ?, ?)
                            """,
                            (
                                payment_reference,
                                "AR",
                                selected_row["id"],
                                payment_date.isoformat(),
                                selected_row["amount"],
                                "Completed"
                            )
                        )

                        execute_query(
                            """
                            UPDATE customer_invoices
                            SET status = 'Paid'
                            WHERE id = ?
                            """,
                            (selected_row["id"],)
                        )

                        st.success(
                            f"Payment recorded successfully. "
                            f"Reference: {payment_reference}"
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Payment recording failed: {error}"
                        )

        else:

            st.info("No outstanding customer invoices.")

        st.divider()

        st.subheader("Payment History")

        payment_history = fetch_all("""
            SELECT
                p.payment_reference,
                p.payment_date,
                p.amount,
                p.status,
                ci.invoice_number,
                c.customer_name
            FROM payments p
            JOIN customer_invoices ci
                ON p.related_invoice_id = ci.id
            JOIN customers c
                ON ci.customer_id = c.id
            WHERE p.payment_type = 'AR'
            ORDER BY p.id DESC
        """)

        if payment_history:

            st.dataframe(
                pd.DataFrame(payment_history),
                width="stretch",
                hide_index=True
            )

        else:

            st.info("No payment receipts recorded yet.")