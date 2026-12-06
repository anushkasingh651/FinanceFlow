import streamlit as st
import pandas as pd

from datetime import date
from database.db import fetch_all, execute_query


def show_payroll():

    st.title("Payroll Accounting")

    st.caption(
        "Manage employee records, process monthly payroll, "
        "calculate deductions and monitor salary liabilities."
    )

    st.divider()

    # --------------------------------------------------
    # FETCH EMPLOYEE AND PAYROLL DATA
    # --------------------------------------------------

    employees = fetch_all("""
        SELECT
            id,
            employee_code,
            employee_name,
            department,
            basic_salary,
            status
        FROM employees
        WHERE status = 'Active'
        ORDER BY employee_name
    """)

    payroll_records = fetch_all("""
        SELECT
            p.id,
            e.employee_code,
            e.employee_name,
            e.department,
            p.payroll_month,
            p.gross_salary,
            p.deductions,
            p.net_salary,
            p.status,
            p.journal_id
        FROM payroll p
        JOIN employees e
            ON p.employee_id = e.id
        ORDER BY p.payroll_month DESC, p.id DESC
    """)

    # --------------------------------------------------
    # KPI CALCULATIONS
    # --------------------------------------------------

    total_employees = len(employees)

    total_payroll = sum(
        float(row["net_salary"])
        for row in payroll_records
    )

    total_gross = sum(
        float(row["gross_salary"])
        for row in payroll_records
    )

    total_deductions = sum(
        float(row["deductions"])
        for row in payroll_records
    )

    processed_count = sum(
        1 for row in payroll_records
        if row["status"] == "Processed"
    )

    # --------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Active Employees",
        total_employees
    )

    col2.metric(
        "Total Net Payroll",
        f"₹{total_payroll:,.2f}"
    )

    col3.metric(
        "Gross Salary",
        f"₹{total_gross:,.2f}"
    )

    col4.metric(
        "Total Deductions",
        f"₹{total_deductions:,.2f}"
    )

    col5.metric(
        "Processed Records",
        processed_count
    )

    st.divider()

    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "Employee Registration",
        "Process Payroll",
        "Payroll Register",
        "Payroll Analytics"
    ])

    # ==================================================
    # TAB 1: EMPLOYEE REGISTRATION
    # ==================================================

    with tab1:

        st.subheader("Register Employee")

        with st.form("employee_registration_form"):

            col1, col2 = st.columns(2)

            with col1:

                employee_code = st.text_input(
                    "Employee ID",
                    placeholder="EMP001"
                )

                employee_name = st.text_input(
                    "Employee Name",
                    placeholder="Enter employee name"
                )

            with col2:

                department = st.selectbox(
                    "Department",
                    [
                        "Finance",
                        "Human Resources",
                        "Operations",
                        "Technology",
                        "Sales",
                        "Marketing",
                        "Administration"
                    ]
                )

                basic_salary = st.number_input(
                    "Monthly Basic Salary (INR)",
                    min_value=0.0,
                    value=25000.0,
                    step=1000.0
                )

            submitted = st.form_submit_button(
                "Register Employee",
                width="stretch"
            )

            if submitted:

                if not employee_code.strip():

                    st.error("Employee ID is required.")

                elif not employee_name.strip():

                    st.error("Employee name is required.")

                elif basic_salary <= 0:

                    st.error("Salary must be greater than zero.")

                else:

                    try:

                        execute_query(
                            """
                            INSERT INTO employees
                            (
                                employee_code,
                                employee_name,
                                department,
                                basic_salary,
                                status
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                employee_code.strip().upper(),
                                employee_name.strip(),
                                department,
                                round(basic_salary, 2),
                                "Active"
                            )
                        )

                        st.success(
                            "Employee registered successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Employee registration failed: {error}"
                        )

        st.divider()

        st.subheader("Employee Directory")

        if employees:

            employee_df = pd.DataFrame(employees)

            st.dataframe(
                employee_df,
                width="stretch",
                hide_index=True
            )

        else:

            st.info("No active employees registered yet.")

    # ==================================================
    # TAB 2: PROCESS PAYROLL
    # ==================================================

    with tab2:

        st.subheader("Monthly Payroll Processing")

        if not employees:

            st.warning(
                "Register at least one active employee before "
                "processing payroll."
            )

        else:

            employee_options = {
                f'{row["employee_code"]} - {row["employee_name"]}':
                row
                for row in employees
            }

            with st.form("payroll_processing_form"):

                selected_employee = st.selectbox(
                    "Select Employee",
                    list(employee_options.keys())
                )

                employee = employee_options[selected_employee]

                st.markdown("### Employee Information")

                col1, col2 = st.columns(2)

                with col1:

                    st.text_input(
                        "Department",
                        value=employee["department"],
                        disabled=True
                    )

                with col2:

                    st.number_input(
                        "Basic Salary (INR)",
                        value=float(employee["basic_salary"]),
                        disabled=True
                    )

                st.markdown("### Payroll Details")

                col3, col4 = st.columns(2)

                with col3:

                    payroll_date = st.date_input(
                        "Payroll Month",
                        value=date.today()
                    )

                with col4:

                    gross_salary = st.number_input(
                        "Gross Salary (INR)",
                        min_value=0.0,
                        value=float(employee["basic_salary"]),
                        step=1000.0
                    )

                deductions = st.number_input(
                    "Total Deductions (INR)",
                    min_value=0.0,
                    value=0.0,
                    step=500.0
                )

                net_salary = round(
                    gross_salary - deductions,
                    2
                )

                st.divider()

                st.markdown("### Payroll Summary")

                col5, col6, col7 = st.columns(3)

                col5.metric(
                    "Gross Salary",
                    f"₹{gross_salary:,.2f}"
                )

                col6.metric(
                    "Deductions",
                    f"₹{deductions:,.2f}"
                )

                col7.metric(
                    "Net Salary",
                    f"₹{net_salary:,.2f}"
                )

                submitted = st.form_submit_button(
                    "Process Payroll",
                    width="stretch"
                )

                if submitted:

                    payroll_month = payroll_date.strftime("%Y-%m")

                    if gross_salary <= 0:

                        st.error(
                            "Gross salary must be greater than zero."
                        )

                    elif deductions > gross_salary:

                        st.error(
                            "Deductions cannot exceed gross salary."
                        )

                    elif net_salary <= 0:

                        st.error(
                            "Net salary must be greater than zero."
                        )

                    else:

                        try:

                            execute_query(
                                """
                                INSERT INTO payroll
                                (
                                    employee_id,
                                    payroll_month,
                                    gross_salary,
                                    deductions,
                                    net_salary,
                                    status
                                )
                                VALUES (?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    employee["id"],
                                    payroll_month,
                                    round(gross_salary, 2),
                                    round(deductions, 2),
                                    net_salary,
                                    "Processed"
                                )
                            )

                            st.success(
                                f"Payroll processed for {payroll_month}."
                            )

                            st.info(
                                f"Net salary payable: ₹{net_salary:,.2f}"
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                "Payroll processing failed. "
                                "Check whether payroll for this employee "
                                f"and month already exists. Details: {error}"
                            )

    # ==================================================
    # TAB 3: PAYROLL REGISTER
    # ==================================================

    with tab3:

        st.subheader("Payroll Register")

        if payroll_records:

            payroll_df = pd.DataFrame(payroll_records)

            search = st.text_input(
                "Search employee or payroll month"
            )

            filtered_df = payroll_df.copy()

            if search.strip():

                filtered_df = filtered_df[
                    filtered_df["employee_name"].astype(str).str.contains(
                        search,
                        case=False,
                        na=False
                    )
                    |
                    filtered_df["employee_code"].astype(str).str.contains(
                        search,
                        case=False,
                        na=False
                    )
                    |
                    filtered_df["payroll_month"].astype(str).str.contains(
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

            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download Payroll Register",
                data=csv_data,
                file_name="financeflow_payroll_register.csv",
                mime="text/csv",
                width="stretch"
            )

        else:

            st.info(
                "No payroll records found. Process your first payroll."
            )

    # ==================================================
    # TAB 4: PAYROLL ANALYTICS
    # ==================================================

    with tab4:

        st.subheader("Payroll Analytics")

        if payroll_records:

            analytics_df = pd.DataFrame(payroll_records)

            analytics_df["gross_salary"] = pd.to_numeric(
                analytics_df["gross_salary"],
                errors="coerce"
            ).fillna(0)

            analytics_df["deductions"] = pd.to_numeric(
                analytics_df["deductions"],
                errors="coerce"
            ).fillna(0)

            analytics_df["net_salary"] = pd.to_numeric(
                analytics_df["net_salary"],
                errors="coerce"
            ).fillna(0)

            col1, col2 = st.columns(2)

            with col1:

                department_summary = analytics_df.groupby(
                    "department",
                    as_index=False
                )["net_salary"].sum()

                st.markdown("### Payroll by Department")

                import plotly.express as px

                fig1 = px.bar(
                    department_summary,
                    x="department",
                    y="net_salary",
                    title="Department-wise Net Payroll",
                    text_auto=".2s"
                )

                fig1.update_layout(
                    template="plotly_white",
                    xaxis_title="Department",
                    yaxis_title="Net Payroll (INR)"
                )

                st.plotly_chart(
                    fig1,
                    width="stretch"
                )

            with col2:

                st.markdown("### Gross Salary vs Net Salary")

                salary_summary = pd.DataFrame({
                    "Salary Type": [
                        "Gross Salary",
                        "Net Salary",
                        "Deductions"
                    ],
                    "Amount": [
                        analytics_df["gross_salary"].sum(),
                        analytics_df["net_salary"].sum(),
                        analytics_df["deductions"].sum()
                    ]
                })

                fig2 = px.pie(
                    salary_summary,
                    names="Salary Type",
                    values="Amount",
                    hole=0.55,
                    title="Payroll Composition"
                )

                fig2.update_layout(
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig2,
                    width="stretch"
                )

            st.markdown("### Monthly Payroll Trend")

            monthly_summary = analytics_df.groupby(
                "payroll_month",
                as_index=False
            )["net_salary"].sum()

            monthly_summary = monthly_summary.sort_values(
                "payroll_month"
            )

            fig3 = px.line(
                monthly_summary,
                x="payroll_month",
                y="net_salary",
                markers=True,
                title="Monthly Net Payroll Trend"
            )

            fig3.update_layout(
                template="plotly_white",
                xaxis_title="Payroll Month",
                yaxis_title="Net Payroll (INR)"
            )

            st.plotly_chart(
                fig3,
                width="stretch"
            )

        else:

            st.info(
                "Payroll analytics will appear after payroll processing."
            )