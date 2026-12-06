import streamlit as st
import pandas as pd
import plotly.express as px

from database.db import fetch_all


def show_dashboard():

    st.title("FinanceFlow Executive Dashboard")

    st.caption(
        "Enterprise Finance | Financial Performance | "
        "Accounting Insights"
    )

    st.divider()

    # --------------------------------------------------
    # FETCH GENERAL LEDGER DATA
    # --------------------------------------------------

    gl_summary = fetch_all("""
        SELECT
            coa.account_code,
            coa.account_name,
            coa.account_type,
            COALESCE(SUM(jl.debit), 0) AS total_debit,
            COALESCE(SUM(jl.credit), 0) AS total_credit
        FROM chart_of_accounts coa
        LEFT JOIN journal_lines jl
            ON coa.account_code = jl.account_code
        LEFT JOIN journal_entries je
            ON jl.journal_id = je.id
            AND je.status = 'Posted'
        GROUP BY
            coa.account_code,
            coa.account_name,
            coa.account_type
        ORDER BY coa.account_code
    """)

    # --------------------------------------------------
    # FINANCIAL CALCULATIONS
    # --------------------------------------------------

    revenue = 0.0
    expenses = 0.0
    assets = 0.0
    liabilities = 0.0
    equity = 0.0

    for row in gl_summary:

        debit = float(row["total_debit"])
        credit = float(row["total_credit"])

        account_type = row["account_type"]

        if account_type == "Revenue":
            revenue += credit - debit

        elif account_type == "Expense":
            expenses += debit - credit

        elif account_type == "Asset":
            assets += debit - credit

        elif account_type == "Liability":
            liabilities += credit - debit

        elif account_type == "Equity":
            equity += credit - debit

    net_profit = revenue - expenses

    # --------------------------------------------------
    # FETCH AP AND AR
    # --------------------------------------------------

    ap_records = fetch_all("""
        SELECT
            amount,
            status
        FROM vendor_invoices
    """)

    ar_records = fetch_all("""
        SELECT
            amount,
            status
        FROM customer_invoices
    """)

    outstanding_ap = sum(
        float(row["amount"])
        for row in ap_records
        if row["status"] != "Paid"
    )

    outstanding_ar = sum(
        float(row["amount"])
        for row in ar_records
        if row["status"] != "Paid"
    )

    total_ap = len(ap_records)
    total_ar = len(ar_records)

    pending_ap = sum(
        1 for row in ap_records
        if row["status"] != "Paid"
    )

    pending_ar = sum(
        1 for row in ar_records
        if row["status"] != "Paid"
    )

    # --------------------------------------------------
    # PAYROLL
    # --------------------------------------------------

    payroll_records = fetch_all("""
        SELECT
            payroll_month,
            gross_salary,
            deductions,
            net_salary
        FROM payroll
    """)

    total_payroll = sum(
        float(row["net_salary"])
        for row in payroll_records
    )

    total_employees = fetch_all("""
        SELECT COUNT(*) AS total
        FROM employees
        WHERE status = 'Active'
    """)

    employee_count = (
        total_employees[0]["total"]
        if total_employees
        else 0
    )

    # --------------------------------------------------
    # JOURNAL COUNTS
    # --------------------------------------------------

    journal_summary = fetch_all("""
        SELECT
            COUNT(*) AS total_journals
        FROM journal_entries
        WHERE status = 'Posted'
    """)

    total_journals = (
        journal_summary[0]["total_journals"]
        if journal_summary
        else 0
    )

    # --------------------------------------------------
    # TOP KPI ROW
    # --------------------------------------------------

    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"₹{revenue:,.2f}"
    )

    col2.metric(
        "Total Expenses",
        f"₹{expenses:,.2f}"
    )

    col3.metric(
        "Net Profit",
        f"₹{net_profit:,.2f}"
    )

    col4.metric(
        "Posted Journals",
        total_journals
    )

    # --------------------------------------------------
    # SECOND KPI ROW
    # --------------------------------------------------

    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Outstanding Receivables",
        f"₹{outstanding_ar:,.2f}"
    )

    col6.metric(
        "Outstanding Payables",
        f"₹{outstanding_ap:,.2f}"
    )

    col7.metric(
        "Net Payroll",
        f"₹{total_payroll:,.2f}"
    )

    col8.metric(
        "Active Employees",
        employee_count
    )

    st.divider()

    # --------------------------------------------------
    # FINANCIAL POSITION
    # --------------------------------------------------

    st.subheader("Financial Position")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Assets",
        f"₹{assets:,.2f}"
    )

    col2.metric(
        "Total Liabilities",
        f"₹{liabilities:,.2f}"
    )

    col3.metric(
        "Total Equity",
        f"₹{equity:,.2f}"
    )

    st.caption(
        "Financial position is based on posted General Ledger entries. "
        "Opening balances and unposted operational transactions are not included."
    )

    st.divider()

    # --------------------------------------------------
    # CHART DATA
    # --------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Revenue vs Expenses")

        performance_df = pd.DataFrame({
            "Financial Metric": [
                "Revenue",
                "Expenses",
                "Net Profit"
            ],
            "Amount": [
                revenue,
                expenses,
                net_profit
            ]
        })

        fig1 = px.bar(
            performance_df,
            x="Financial Metric",
            y="Amount",
            title="Financial Performance",
            text_auto=".2s"
        )

        fig1.update_layout(
            template="plotly_white",
            xaxis_title="",
            yaxis_title="Amount (INR)"
        )

        st.plotly_chart(
            fig1,
            width="stretch"
        )

    with col2:

        st.subheader("Accounts Payable vs Receivable")

        working_capital_df = pd.DataFrame({
            "Category": [
                "Accounts Receivable",
                "Accounts Payable"
            ],
            "Amount": [
                outstanding_ar,
                outstanding_ap
            ]
        })

        fig2 = px.pie(
            working_capital_df,
            names="Category",
            values="Amount",
            hole=0.55,
            title="Outstanding Balances"
        )

        fig2.update_layout(
            template="plotly_white"
        )

        st.plotly_chart(
            fig2,
            width="stretch"
        )

    st.divider()

    # --------------------------------------------------
    # MONTHLY REVENUE TREND
    # --------------------------------------------------

    st.subheader("Monthly Financial Trends")

    monthly_data = fetch_all("""
        SELECT
            substr(je.posting_date, 1, 7) AS month,
            coa.account_type,
            SUM(jl.debit) AS total_debit,
            SUM(jl.credit) AS total_credit
        FROM journal_lines jl
        JOIN journal_entries je
            ON jl.journal_id = je.id
        JOIN chart_of_accounts coa
            ON jl.account_code = coa.account_code
        WHERE je.status = 'Posted'
        AND coa.account_type IN ('Revenue', 'Expense')
        GROUP BY
            substr(je.posting_date, 1, 7),
            coa.account_type
        ORDER BY month
    """)

    if monthly_data:

        trend_df = pd.DataFrame(monthly_data)

        trend_df["Amount"] = trend_df.apply(
            lambda row: (
                float(row["total_credit"]) - float(row["total_debit"])
                if row["account_type"] == "Revenue"
                else float(row["total_debit"]) - float(row["total_credit"])
            ),
            axis=1
        )

        trend_df = trend_df.rename(
            columns={
                "month": "Month",
                "account_type": "Category"
            }
        )

        fig3 = px.line(
            trend_df,
            x="Month",
            y="Amount",
            color="Category",
            markers=True,
            title="Monthly Revenue and Expense Trend"
        )

        fig3.update_layout(
            template="plotly_white",
            xaxis_title="Month",
            yaxis_title="Amount (INR)"
        )

        st.plotly_chart(
            fig3,
            width="stretch"
        )

    else:

        st.info(
            "Monthly financial trends will appear after "
            "transactions are posted to the General Ledger."
        )

    st.divider()

    # --------------------------------------------------
    # RECENT JOURNAL ENTRIES
    # --------------------------------------------------

    st.subheader("Recent Journal Entries")

    recent_journals = fetch_all("""
        SELECT
            je.document_number,
            je.posting_date,
            je.reference_type,
            je.description,
            je.status,
            COALESCE(SUM(jl.debit), 0) AS total_debit,
            COALESCE(SUM(jl.credit), 0) AS total_credit
        FROM journal_entries je
        LEFT JOIN journal_lines jl
            ON je.id = jl.journal_id
        GROUP BY je.id
        ORDER BY je.id DESC
        LIMIT 10
    """)

    if recent_journals:

        recent_df = pd.DataFrame(recent_journals)

        st.dataframe(
            recent_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info(
            "No journal entries available. "
            "Create your first financial transaction."
        )

    st.divider()

    # --------------------------------------------------
    # OPERATIONAL SUMMARY
    # --------------------------------------------------

    st.subheader("Operational Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total AP Invoices",
        total_ap
    )

    col2.metric(
        "Pending AP Invoices",
        pending_ap
    )

    col3.metric(
        "Total AR Invoices",
        total_ar
    )

    col4.metric(
        "Pending AR Invoices",
        pending_ar
    )

    st.divider()

    st.caption(
        "FinanceFlow | Enterprise Finance & SAP FI Process Simulator | "
        "Educational project, not an actual SAP implementation."
    )