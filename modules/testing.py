import streamlit as st
import pandas as pd

from datetime import datetime
from database.db import fetch_all, execute_query


def show_testing():

    st.title("Testing & Controls")

    st.caption(
        "Validate financial transactions, monitor accounting controls, "
        "identify exceptions and maintain test execution records."
    )

    st.divider()

    # --------------------------------------------------
    # CONTROL CHECKS
    # --------------------------------------------------

    def get_control_results():

        results = []

        # 1. Unbalanced journal entries
        unbalanced = fetch_all("""
            SELECT
                je.id,
                je.document_number,
                COALESCE(SUM(jl.debit), 0) AS total_debit,
                COALESCE(SUM(jl.credit), 0) AS total_credit
            FROM journal_entries je
            LEFT JOIN journal_lines jl
                ON je.id = jl.journal_id
            WHERE je.status = 'Posted'
            GROUP BY je.id
            HAVING ABS(
                COALESCE(SUM(jl.debit), 0)
                - COALESCE(SUM(jl.credit), 0)
            ) > 0.01
        """)

        results.append({
            "Control": "Journal Debit-Credit Balance",
            "Category": "General Ledger",
            "Exceptions": len(unbalanced),
            "Status": "Pass" if not unbalanced else "Fail"
        })

        # 2. Duplicate vendor invoices
        duplicate_vendor = fetch_all("""
            SELECT
                vendor_id,
                invoice_number,
                COUNT(*) AS record_count
            FROM vendor_invoices
            GROUP BY vendor_id, invoice_number
            HAVING COUNT(*) > 1
        """)

        results.append({
            "Control": "Duplicate Vendor Invoices",
            "Category": "Accounts Payable",
            "Exceptions": len(duplicate_vendor),
            "Status": "Pass" if not duplicate_vendor else "Fail"
        })

        # 3. Duplicate customer invoices
        duplicate_customer = fetch_all("""
            SELECT
                invoice_number,
                COUNT(*) AS record_count
            FROM customer_invoices
            GROUP BY invoice_number
            HAVING COUNT(*) > 1
        """)

        results.append({
            "Control": "Duplicate Customer Invoices",
            "Category": "Accounts Receivable",
            "Exceptions": len(duplicate_customer),
            "Status": "Pass" if not duplicate_customer else "Fail"
        })

        # 4. Paid vendor invoices without journal posting
        paid_ap = fetch_all("""
            SELECT id, invoice_number
            FROM vendor_invoices
            WHERE status = 'Paid'
            AND journal_id IS NULL
        """)

        results.append({
            "Control": "Paid AP Invoices Without GL Posting",
            "Category": "Accounts Payable",
            "Exceptions": len(paid_ap),
            "Status": "Pass" if not paid_ap else "Fail"
        })

        # 5. Paid customer invoices without journal posting
        paid_ar = fetch_all("""
            SELECT id, invoice_number
            FROM customer_invoices
            WHERE status = 'Paid'
            AND journal_id IS NULL
        """)

        results.append({
            "Control": "Paid AR Invoices Without GL Posting",
            "Category": "Accounts Receivable",
            "Exceptions": len(paid_ar),
            "Status": "Pass" if not paid_ar else "Fail"
        })

        # 6. Payroll calculation validation
        invalid_payroll = fetch_all("""
            SELECT id
            FROM payroll
            WHERE gross_salary <= 0
            OR deductions < 0
            OR net_salary <= 0
            OR ABS(gross_salary - deductions - net_salary) > 0.01
        """)

        results.append({
            "Control": "Payroll Calculation Validation",
            "Category": "Payroll",
            "Exceptions": len(invalid_payroll),
            "Status": "Pass" if not invalid_payroll else "Fail"
        })

        # 7. Invoice amount validation
        invalid_ap = fetch_all("""
            SELECT id
            FROM vendor_invoices
            WHERE amount <= 0
        """)

        invalid_ar = fetch_all("""
            SELECT id
            FROM customer_invoices
            WHERE amount <= 0
        """)

        invalid_invoice_count = len(invalid_ap) + len(invalid_ar)

        results.append({
            "Control": "Invoice Amount Validation",
            "Category": "Billing",
            "Exceptions": invalid_invoice_count,
            "Status": "Pass" if not invalid_invoice_count else "Fail"
        })

        return results

    control_results = get_control_results()

    control_df = pd.DataFrame(control_results)

    total_controls = len(control_results)

    passed_controls = sum(
        1 for row in control_results
        if row["Status"] == "Pass"
    )

    failed_controls = total_controls - passed_controls

    total_exceptions = sum(
        row["Exceptions"]
        for row in control_results
    )

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Controls",
        total_controls
    )

    col2.metric(
        "Passed Controls",
        passed_controls
    )

    col3.metric(
        "Failed Controls",
        failed_controls
    )

    col4.metric(
        "Total Exceptions",
        total_exceptions
    )

    st.divider()

    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "Control Dashboard",
        "Test Case Management",
        "Exception Details",
        "Audit Log"
    ])

    # ==================================================
    # TAB 1: CONTROL DASHBOARD
    # ==================================================

    with tab1:

        st.subheader("Financial Control Dashboard")

        st.dataframe(
            control_df,
            width="stretch",
            hide_index=True
        )

        if failed_controls == 0:

            st.success(
                "All current control checks passed."
            )

        else:

            st.error(
                f"{failed_controls} control(s) failed. "
                "Review the exception details."
            )

        st.divider()

        st.subheader("Control Execution Summary")

        if not control_df.empty:

            import plotly.express as px

            fig = px.bar(
                control_df,
                x="Control",
                y="Exceptions",
                color="Status",
                title="Exceptions by Financial Control",
                text="Exceptions"
            )

            fig.update_layout(
                template="plotly_white",
                xaxis_title="Control",
                yaxis_title="Exception Count",
                xaxis_tickangle=-35
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        if st.button(
            "Refresh Control Checks",
            width="stretch"
        ):

            st.rerun()

    # ==================================================
    # TAB 2: TEST CASE MANAGEMENT
    # ==================================================

    with tab2:

        st.subheader("Create Functional Test Case")

        with st.form("test_case_form"):

            test_name = st.text_input(
                "Test Case Name",
                placeholder="Example: Validate journal debit-credit balance"
            )

            expected_result = st.text_area(
                "Expected Result",
                placeholder="Debit total should equal credit total."
            )

            actual_result = st.text_area(
                "Actual Result",
                placeholder="Enter observed result after testing."
            )

            test_status = st.selectbox(
                "Test Status",
                [
                    "Not Run",
                    "Passed",
                    "Failed",
                    "Blocked"
                ]
            )

            submitted = st.form_submit_button(
                "Save Test Case",
                width="stretch"
            )

            if submitted:

                if not test_name.strip():

                    st.error(
                        "Test case name is required."
                    )

                elif not expected_result.strip():

                    st.error(
                        "Expected result is required."
                    )

                else:

                    executed_at = (
                        datetime.now().isoformat(timespec="seconds")
                        if test_status != "Not Run"
                        else None
                    )

                    try:

                        execute_query(
                            """
                            INSERT INTO test_cases
                            (
                                test_name,
                                expected_result,
                                actual_result,
                                status,
                                executed_at
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                test_name.strip(),
                                expected_result.strip(),
                                actual_result.strip(),
                                test_status,
                                executed_at
                            )
                        )

                        st.success(
                            "Test case saved successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to save test case: {error}"
                        )

        st.divider()

        st.subheader("Test Execution Register")

        test_cases = fetch_all("""
            SELECT
                id,
                test_name,
                expected_result,
                actual_result,
                status,
                executed_at
            FROM test_cases
            ORDER BY id DESC
        """)

        if test_cases:

            test_df = pd.DataFrame(test_cases)

            st.dataframe(
                test_df,
                width="stretch",
                hide_index=True
            )

            passed_tests = sum(
                1 for row in test_cases
                if row["status"] == "Passed"
            )

            failed_tests = sum(
                1 for row in test_cases
                if row["status"] == "Failed"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Test Cases",
                len(test_cases)
            )

            col2.metric(
                "Passed Tests",
                passed_tests
            )

            col3.metric(
                "Failed Tests",
                failed_tests
            )

        else:

            st.info(
                "No test cases have been created yet."
            )

    # ==================================================
    # TAB 3: EXCEPTION DETAILS
    # ==================================================

    with tab3:

        st.subheader("Financial Exception Register")

        unbalanced = fetch_all("""
            SELECT
                je.document_number,
                je.posting_date,
                je.description,
                COALESCE(SUM(jl.debit), 0) AS total_debit,
                COALESCE(SUM(jl.credit), 0) AS total_credit
            FROM journal_entries je
            LEFT JOIN journal_lines jl
                ON je.id = jl.journal_id
            WHERE je.status = 'Posted'
            GROUP BY je.id
            HAVING ABS(
                COALESCE(SUM(jl.debit), 0)
                - COALESCE(SUM(jl.credit), 0)
            ) > 0.01
        """)

        if unbalanced:

            st.markdown("### Unbalanced Journal Entries")

            st.dataframe(
                pd.DataFrame(unbalanced),
                width="stretch",
                hide_index=True
            )

        else:

            st.success(
                "No unbalanced journal entries detected."
            )

        st.divider()

        paid_ap = fetch_all("""
            SELECT
                invoice_number,
                amount,
                status
            FROM vendor_invoices
            WHERE status = 'Paid'
            AND journal_id IS NULL
        """)

        if paid_ap:

            st.markdown("### Paid AP Invoices Without GL Posting")

            st.dataframe(
                pd.DataFrame(paid_ap),
                width="stretch",
                hide_index=True
            )

        else:

            st.success(
                "No paid AP invoice exceptions detected."
            )

        st.divider()

        paid_ar = fetch_all("""
            SELECT
                invoice_number,
                amount,
                status
            FROM customer_invoices
            WHERE status = 'Paid'
            AND journal_id IS NULL
        """)

        if paid_ar:

            st.markdown("### Paid AR Invoices Without GL Posting")

            st.dataframe(
                pd.DataFrame(paid_ar),
                width="stretch",
                hide_index=True
            )

        else:

            st.success(
                "No paid AR invoice exceptions detected."
            )

        st.divider()

        invalid_payroll = fetch_all("""
            SELECT
                id,
                payroll_month,
                gross_salary,
                deductions,
                net_salary
            FROM payroll
            WHERE gross_salary <= 0
            OR deductions < 0
            OR net_salary <= 0
            OR ABS(gross_salary - deductions - net_salary) > 0.01
        """)

        if invalid_payroll:

            st.markdown("### Payroll Calculation Exceptions")

            st.dataframe(
                pd.DataFrame(invalid_payroll),
                width="stretch",
                hide_index=True
            )

        else:

            st.success(
                "No payroll calculation exceptions detected."
            )

    # ==================================================
    # TAB 4: AUDIT LOG
    # ==================================================

    with tab4:

        st.subheader("FinanceFlow Audit Log")

        audit_records = fetch_all("""
            SELECT
                id,
                action,
                entity_type,
                entity_id,
                details,
                created_at
            FROM audit_log
            ORDER BY id DESC
        """)

        if audit_records:

            st.dataframe(
                pd.DataFrame(audit_records),
                width="stretch",
                hide_index=True
            )

        else:

            st.info(
                "No audit log entries found yet. "
                "Audit logging can be expanded across transaction modules."
            )