import streamlit as st
import pandas as pd
from datetime import date, timedelta

from database.db import fetch_all, execute_query


def show_accounts_payable():

    st.title("Accounts Payable")
    st.markdown(
        "Manage vendor information, supplier invoices, outstanding liabilities "
        "and payment records."
    )

    st.divider()

    # --------------------------------------------------
    # AP SUMMARY
    # --------------------------------------------------

    invoices = fetch_all("""
        SELECT
            vi.id,
            vi.invoice_number,
            vi.invoice_date,
            vi.due_date,
            vi.amount,
            vi.status,
            v.vendor_name,
            v.vendor_code
        FROM vendor_invoices vi
        JOIN vendors v ON vi.vendor_id = v.id
        ORDER BY vi.id DESC
    """)

    invoice_df = pd.DataFrame(invoices) if invoices else pd.DataFrame()

    if not invoice_df.empty:

        pending_amount = invoice_df.loc[
            invoice_df["status"] == "Pending", "amount"
        ].sum()

        paid_amount = invoice_df.loc[
            invoice_df["status"] == "Paid", "amount"
        ].sum()

        total_invoices = len(invoice_df)

        pending_count = len(
            invoice_df[invoice_df["status"] == "Pending"]
        )

    else:
        pending_amount = 0
        paid_amount = 0
        total_invoices = 0
        pending_count = 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Invoices", total_invoices)
    col2.metric("Pending Invoices", pending_count)
    col3.metric("Outstanding Payables", f"₹{pending_amount:,.2f}")
    col4.metric("Paid Amount", f"₹{paid_amount:,.2f}")

    st.divider()

    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "Register Vendor",
        "Create Invoice",
        "Manage Invoices",
        "Payment Tracking"
    ])

    # --------------------------------------------------
    # REGISTER VENDOR
    # --------------------------------------------------

    with tab1:

        st.subheader("Vendor Registration")

        with st.form("vendor_registration_form"):

            col1, col2 = st.columns(2)

            with col1:
                vendor_code = st.text_input(
                    "Vendor Code",
                    placeholder="VEN001"
                )

                vendor_name = st.text_input(
                    "Vendor Name"
                )

            with col2:
                vendor_email = st.text_input(
                    "Vendor Email"
                )

                opening_balance = st.number_input(
                    "Opening Balance (INR)",
                    min_value=0.0,
                    value=0.0,
                    step=500.0
                )

            vendor_submitted = st.form_submit_button(
                "Register Vendor",
                width="stretch"
            )

            if vendor_submitted:

                if not vendor_code.strip() or not vendor_name.strip():
                    st.error("Vendor code and vendor name are required.")

                else:

                    try:
                        execute_query(
                            """
                            INSERT INTO vendors
                            (vendor_code, vendor_name, email, opening_balance, status)
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                vendor_code.strip().upper(),
                                vendor_name.strip(),
                                vendor_email.strip(),
                                round(opening_balance, 2),
                                "Active"
                            )
                        )

                        st.success("Vendor registered successfully.")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Vendor registration failed: {error}")

    # --------------------------------------------------
    # CREATE VENDOR INVOICE
    # --------------------------------------------------

    with tab2:

        st.subheader("Supplier Invoice Entry")

        vendors = fetch_all("""
            SELECT id, vendor_code, vendor_name
            FROM vendors
            WHERE status = 'Active'
            ORDER BY vendor_name
        """)

        if not vendors:

            st.warning("Register a vendor before creating an invoice.")

        else:

            vendor_options = {
                f"{vendor['vendor_code']} - {vendor['vendor_name']}":
                vendor["id"]
                for vendor in vendors
            }

            with st.form("vendor_invoice_form"):

                selected_vendor = st.selectbox(
                    "Select Vendor",
                    list(vendor_options.keys())
                )

                col1, col2 = st.columns(2)

                with col1:
                    invoice_number = st.text_input(
                        "Supplier Invoice Number"
                    )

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
                        value=10000.00,
                        step=500.00
                    )

                invoice_submitted = st.form_submit_button(
                    "Save Invoice",
                    width="stretch"
                )

                if invoice_submitted:

                    vendor_id = vendor_options[selected_vendor]

                    if not invoice_number.strip():
                        st.error("Invoice number is required.")

                    elif due_date < invoice_date:
                        st.error("Due date cannot be before invoice date.")

                    else:

                        try:
                            execute_query(
                                """
                                INSERT INTO vendor_invoices
                                (
                                    invoice_number,
                                    vendor_id,
                                    invoice_date,
                                    due_date,
                                    amount,
                                    status
                                )
                                VALUES (?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    invoice_number.strip().upper(),
                                    vendor_id,
                                    invoice_date.isoformat(),
                                    due_date.isoformat(),
                                    round(invoice_amount, 2),
                                    "Pending"
                                )
                            )

                            st.success("Supplier invoice saved successfully.")
                            st.rerun()

                        except Exception as error:
                            error_message = str(error).lower()

                            if "unique" in error_message:
                                st.error(
                                    "Duplicate invoice detected for this vendor."
                                )
                            else:
                                st.error(f"Invoice creation failed: {error}")

    # --------------------------------------------------
    # MANAGE INVOICES
    # --------------------------------------------------

    with tab3:

        st.subheader("Supplier Invoice Register")

        if not invoice_df.empty:

            st.dataframe(
                invoice_df,
                width="stretch",
                hide_index=True
            )

            st.markdown("### Invoice Status Management")

            invoice_options = {
                f"{row['invoice_number']} | {row['vendor_name']}":
                row["id"]
                for _, row in invoice_df.iterrows()
                if row["status"] == "Pending"
            }

            if invoice_options:

                with st.form("invoice_status_form"):

                    selected_invoice = st.selectbox(
                        "Select Invoice",
                        list(invoice_options.keys())
                    )

                    new_status = st.selectbox(
                        "Update Status",
                        ["Approved", "On Hold"]
                    )

                    status_submitted = st.form_submit_button(
                        "Update Invoice Status",
                        width="stretch"
                    )

                    if status_submitted:

                        execute_query(
                            """
                            UPDATE vendor_invoices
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

            else:
                st.info("No pending invoices available for status updates.")

        else:
            st.info("No supplier invoices found.")

    # --------------------------------------------------
    # PAYMENT TRACKING
    # --------------------------------------------------

    with tab4:

        st.subheader("Vendor Payment Processing")

        payment_invoices = fetch_all("""
            SELECT
                vi.id,
                vi.invoice_number,
                vi.amount,
                vi.vendor_id,
                v.vendor_name
            FROM vendor_invoices vi
            JOIN vendors v ON vi.vendor_id = v.id
            WHERE vi.status IN ('Pending', 'Approved')
            ORDER BY vi.due_date
        """)

        if payment_invoices:

            payment_options = {
                f"{row['invoice_number']} | {row['vendor_name']} | ₹{row['amount']:,.2f}":
                row
                for row in payment_invoices
            }

            with st.form("vendor_payment_form"):

                selected_payment = st.selectbox(
                    "Select Invoice for Payment",
                    list(payment_options.keys())
                )

                payment_date = st.date_input(
                    "Payment Date",
                    value=date.today()
                )

                payment_submitted = st.form_submit_button(
                    "Record Payment",
                    width="stretch"
                )

                if payment_submitted:

                    selected_row = payment_options[selected_payment]

                    try:

                        payment_reference = (
                            "PAY-" + str(selected_row["id"]) + "-"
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
                                "AP",
                                selected_row["id"],
                                payment_date.isoformat(),
                                selected_row["amount"],
                                "Completed"
                            )
                        )

                        execute_query(
                            """
                            UPDATE vendor_invoices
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
                        st.error(f"Payment processing failed: {error}")

        else:
            st.info("No unpaid supplier invoices available.")

        st.markdown("### Payment History")

        payment_history = fetch_all("""
            SELECT
                p.payment_reference,
                p.payment_date,
                p.amount,
                p.status,
                vi.invoice_number,
                v.vendor_name
            FROM payments p
            JOIN vendor_invoices vi
                ON p.related_invoice_id = vi.id
            JOIN vendors v
                ON vi.vendor_id = v.id
            WHERE p.payment_type = 'AP'
            ORDER BY p.id DESC
        """)

        if payment_history:

            st.dataframe(
                pd.DataFrame(payment_history),
                width="stretch",
                hide_index=True
            )

        else:
            st.info("No payment records available.")