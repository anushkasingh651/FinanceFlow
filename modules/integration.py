import streamlit as st
import pandas as pd

from datetime import date
from database.db import fetch_all, execute_query


# --------------------------------------------------
# ACCOUNTING JOURNAL POSTING
# --------------------------------------------------

def post_journal(
    document_number,
    posting_date,
    reference_type,
    reference_id,
    description,
    debit_account,
    credit_account,
    amount
):

    amount = round(float(amount), 2)

    if amount <= 0:
        raise ValueError("Journal amount must be greater than zero.")

    if debit_account == credit_account:
        raise ValueError("Debit and credit accounts cannot be the same.")

    existing = fetch_all(
        """
        SELECT id
        FROM journal_entries
        WHERE document_number = ?
        """,
        (document_number,)
    )

    if existing:
        raise ValueError(
            f"Journal {document_number} has already been posted."
        )

    journal_id = execute_query(
        """
        INSERT INTO journal_entries
        (
            document_number,
            posting_date,
            reference_type,
            reference_id,
            description,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            document_number,
            posting_date,
            reference_type,
            reference_id,
            description,
            "Posted"
        )
    )

    execute_query(
        """
        INSERT INTO journal_lines
        (
            journal_id,
            account_code,
            debit,
            credit
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            journal_id,
            debit_account,
            amount,
            0
        )
    )

    execute_query(
        """
        INSERT INTO journal_lines
        (
            journal_id,
            account_code,
            debit,
            credit
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            journal_id,
            credit_account,
            0,
            amount
        )
    )

    return journal_id


# --------------------------------------------------
# MAIN INTEGRATION PAGE
# --------------------------------------------------

def show_integration():

    st.title("Finance Integration")

    st.caption(
        "Simulate financial integration between operational "
        "modules and General Ledger."
    )

    st.warning(
        "Educational SAP-inspired simulator. "
        "This module does not connect to a live SAP system."
    )

    st.divider()

    # --------------------------------------------------
    # FETCH SOURCE TRANSACTIONS
    # --------------------------------------------------

    vendor_invoices = fetch_all("""
        SELECT
            id,
            invoice_number,
            invoice_date,
            amount,
            status,
            journal_id
        FROM vendor_invoices
        ORDER BY id DESC
    """)

    customer_invoices = fetch_all("""
        SELECT
            id,
            invoice_number,
            invoice_date,
            amount,
            status,
            journal_id
        FROM customer_invoices
        ORDER BY id DESC
    """)

    payroll_records = fetch_all("""
        SELECT
            id,
            payroll_month,
            gross_salary,
            deductions,
            net_salary,
            status,
            journal_id
        FROM payroll
        ORDER BY id DESC
    """)

    # --------------------------------------------------
    # INTEGRATION KPIs
    # --------------------------------------------------

    ap_posted = sum(
        1 for row in vendor_invoices
        if row["journal_id"] is not None
    )

    ar_posted = sum(
        1 for row in customer_invoices
        if row["journal_id"] is not None
    )

    payroll_posted = sum(
        1 for row in payroll_records
        if row["journal_id"] is not None
    )

    total_posted = (
        ap_posted + ar_posted + payroll_posted
    )

    pending_posting = (
        len(vendor_invoices) - ap_posted
        + len(customer_invoices) - ar_posted
        + len(payroll_records) - payroll_posted
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "AP Posted",
        ap_posted
    )

    col2.metric(
        "AR Posted",
        ar_posted
    )

    col3.metric(
        "Payroll Posted",
        payroll_posted
    )

    col4.metric(
        "Total Posted",
        total_posted
    )

    col5.metric(
        "Pending Posting",
        pending_posting
    )

    st.divider()

    # --------------------------------------------------
    # INTEGRATION TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "AP Integration",
        "AR Integration",
        "Payroll Integration",
        "Integration History"
    ])

    # ==================================================
    # TAB 1: ACCOUNTS PAYABLE
    # ==================================================

    with tab1:

        st.subheader("Accounts Payable → General Ledger")

        st.markdown(
            """
            **Accounting entry**

            | Account | Debit | Credit |
            |---|---:|---:|
            | Operating Expenses (5000) | Invoice Amount | — |
            | Accounts Payable (2000) | — | Invoice Amount |
            """
        )

        pending_ap = [
            row for row in vendor_invoices
            if row["journal_id"] is None
            and row["status"] in ["Pending", "Approved"]
        ]

        if pending_ap:

            ap_options = {
                f'{row["invoice_number"]} - ₹{float(row["amount"]):,.2f}':
                row
                for row in pending_ap
            }

            selected_ap = st.selectbox(
                "Select Vendor Invoice",
                list(ap_options.keys()),
                key="integration_ap_select"
            )

            ap_invoice = ap_options[selected_ap]

            st.info(
                f"Invoice Amount: ₹{float(ap_invoice['amount']):,.2f}"
            )

            if st.button(
                "Post AP Invoice to GL",
                width="stretch"
            ):

                try:

                    journal_id = post_journal(
                        document_number=f"AP-GL-{ap_invoice['id']}",
                        posting_date=ap_invoice["invoice_date"],
                        reference_type="AP",
                        reference_id=ap_invoice["id"],
                        description=(
                            f"AP invoice posting: "
                            f"{ap_invoice['invoice_number']}"
                        ),
                        debit_account="5000",
                        credit_account="2000",
                        amount=ap_invoice["amount"]
                    )

                    execute_query(
                        """
                        UPDATE vendor_invoices
                        SET journal_id = ?
                        WHERE id = ?
                        """,
                        (
                            journal_id,
                            ap_invoice["id"]
                        )
                    )

                    st.success(
                        "Accounts Payable invoice posted to General Ledger."
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"AP integration failed: {error}"
                    )

        else:

            st.success(
                "No eligible unposted AP invoices found."
            )

    # ==================================================
    # TAB 2: ACCOUNTS RECEIVABLE
    # ==================================================

    with tab2:

        st.subheader("Accounts Receivable → General Ledger")

        st.markdown(
            """
            **Accounting entry**

            | Account | Debit | Credit |
            |---|---:|---:|
            | Accounts Receivable (1100) | Invoice Amount | — |
            | Sales Revenue (4000) | — | Invoice Amount |
            """
        )

        pending_ar = [
            row for row in customer_invoices
            if row["journal_id"] is None
            and row["status"] in ["Pending", "Approved"]
        ]

        if pending_ar:

            ar_options = {
                f'{row["invoice_number"]} - ₹{float(row["amount"]):,.2f}':
                row
                for row in pending_ar
            }

            selected_ar = st.selectbox(
                "Select Customer Invoice",
                list(ar_options.keys()),
                key="integration_ar_select"
            )

            ar_invoice = ar_options[selected_ar]

            st.info(
                f"Invoice Amount: ₹{float(ar_invoice['amount']):,.2f}"
            )

            if st.button(
                "Post AR Invoice to GL",
                width="stretch"
            ):

                try:

                    journal_id = post_journal(
                        document_number=f"AR-GL-{ar_invoice['id']}",
                        posting_date=ar_invoice["invoice_date"],
                        reference_type="AR",
                        reference_id=ar_invoice["id"],
                        description=(
                            f"AR invoice posting: "
                            f"{ar_invoice['invoice_number']}"
                        ),
                        debit_account="1100",
                        credit_account="4000",
                        amount=ar_invoice["amount"]
                    )

                    execute_query(
                        """
                        UPDATE customer_invoices
                        SET journal_id = ?
                        WHERE id = ?
                        """,
                        (
                            journal_id,
                            ar_invoice["id"]
                        )
                    )

                    st.success(
                        "Accounts Receivable invoice posted to General Ledger."
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"AR integration failed: {error}"
                    )

        else:

            st.success(
                "No eligible unposted AR invoices found."
            )

    # ==================================================
    # TAB 3: PAYROLL INTEGRATION
    # ==================================================

    with tab3:

        st.subheader("Payroll → General Ledger")

        st.markdown(
            """
            **Accounting entry**

            | Account | Debit | Credit |
            |---|---:|---:|
            | Salary Expenses (5100) | Gross Salary | — |
            | Salary Payable (2100) | — | Net Salary |
            | Tax Payable (2200) | — | Deductions |
            """
        )

        pending_payroll = [
            row for row in payroll_records
            if row["journal_id"] is None
        ]

        if pending_payroll:

            payroll_options = {
                f'Payroll #{row["id"]} - {row["payroll_month"]}':
                row
                for row in pending_payroll
            }

            selected_payroll = st.selectbox(
                "Select Payroll Record",
                list(payroll_options.keys()),
                key="integration_payroll_select"
            )

            payroll = payroll_options[selected_payroll]

            gross = round(float(payroll["gross_salary"]), 2)
            deductions = round(float(payroll["deductions"]), 2)
            net = round(float(payroll["net_salary"]), 2)

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Gross Salary",
                f"₹{gross:,.2f}"
            )

            col2.metric(
                "Deductions",
                f"₹{deductions:,.2f}"
            )

            col3.metric(
                "Net Salary",
                f"₹{net:,.2f}"
            )

            if st.button(
                "Post Payroll to GL",
                width="stretch"
            ):

                try:

                    if round(net + deductions, 2) != gross:

                        raise ValueError(
                            "Payroll does not balance. "
                            "Net salary plus deductions must equal gross salary."
                        )

                    journal_id = execute_query(
                        """
                        INSERT INTO journal_entries
                        (
                            document_number,
                            posting_date,
                            reference_type,
                            reference_id,
                            description,
                            status
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            f"PAY-GL-{payroll['id']}",
                            date.today().isoformat(),
                            "PAYROLL",
                            payroll["id"],
                            f"Payroll posting for {payroll['payroll_month']}",
                            "Posted"
                        )
                    )

                    execute_query(
                        """
                        INSERT INTO journal_lines
                        (
                            journal_id,
                            account_code,
                            debit,
                            credit
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            journal_id,
                            "5100",
                            gross,
                            0
                        )
                    )

                    if deductions > 0:

                        execute_query(
                            """
                            INSERT INTO journal_lines
                            (
                                journal_id,
                                account_code,
                                debit,
                                credit
                            )
                            VALUES (?, ?, ?, ?)
                            """,
                            (
                                journal_id,
                                "2200",
                                0,
                                deductions
                            )
                        )

                    execute_query(
                        """
                        INSERT INTO journal_lines
                        (
                            journal_id,
                            account_code,
                            debit,
                            credit
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            journal_id,
                            "2100",
                            0,
                            net
                        )
                    )

                    execute_query(
                        """
                        UPDATE payroll
                        SET journal_id = ?
                        WHERE id = ?
                        """,
                        (
                            journal_id,
                            payroll["id"]
                        )
                    )

                    st.success(
                        "Payroll successfully posted to General Ledger."
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Payroll integration failed: {error}"
                    )

        else:

            st.success(
                "No unposted payroll records found."
            )

    # ==================================================
    # TAB 4: INTEGRATION HISTORY
    # ==================================================

    with tab4:

        st.subheader("General Ledger Integration History")

        journals = fetch_all("""
            SELECT
                je.id,
                je.document_number,
                je.posting_date,
                je.reference_type,
                je.reference_id,
                je.description,
                je.status,
                COALESCE(SUM(jl.debit), 0) AS total_debit,
                COALESCE(SUM(jl.credit), 0) AS total_credit
            FROM journal_entries je
            LEFT JOIN journal_lines jl
                ON je.id = jl.journal_id
            WHERE je.reference_type IN ('AP', 'AR', 'PAYROLL')
            GROUP BY je.id
            ORDER BY je.id DESC
        """)

        if journals:

            history_df = pd.DataFrame(journals)

            history_df["Difference"] = (
                history_df["total_debit"]
                - history_df["total_credit"]
            ).round(2)

            st.dataframe(
                history_df,
                width="stretch",
                hide_index=True
            )

            unbalanced = history_df[
                history_df["Difference"].abs() > 0.01
            ]

            if unbalanced.empty:

                st.success(
                    "All displayed integration journals are balanced."
                )

            else:

                st.error(
                    f"{len(unbalanced)} unbalanced integration journal(s) detected."
                )

        else:

            st.info(
                "No integration journal entries found yet."
            )

        st.divider()

        st.subheader("Integration Control Summary")

        st.write(
            f"Vendor invoices: {len(vendor_invoices)}"
        )

        st.write(
            f"Customer invoices: {len(customer_invoices)}"
        )

        st.write(
            f"Payroll records: {len(payroll_records)}"
        )

        st.write(
            f"Total integration postings: {total_posted}"
        )