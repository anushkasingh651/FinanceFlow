import streamlit as st
import pandas as pd
from datetime import date, datetime

from database.db import fetch_all, execute_query


def show_general_ledger():

    st.title("General Ledger")
    st.markdown(
        "Manage journal entries, validate debit-credit balances "
        "and review financial account balances."
    )

    st.divider()

    # --------------------------------------------------
    # CHART OF ACCOUNTS
    # --------------------------------------------------

    st.subheader("Chart of Accounts")

    accounts = fetch_all("""
        SELECT account_code, account_name, account_type, normal_balance
        FROM chart_of_accounts
        WHERE is_active = 1
        ORDER BY account_code
    """)

    if accounts:
        accounts_df = pd.DataFrame(accounts)
        st.dataframe(accounts_df, width="stretch", hide_index=True)
    else:
        st.warning("No accounts found in the Chart of Accounts.")

    st.divider()

    # --------------------------------------------------
    # CREATE JOURNAL ENTRY
    # --------------------------------------------------

    st.subheader("Create Journal Entry")

    if not accounts:
        st.error("Create accounts in the Chart of Accounts first.")
        return

    account_options = {
        f"{account['account_code']} - {account['account_name']}":
        account["account_code"]
        for account in accounts
    }

    with st.form("journal_entry_form"):

        col1, col2 = st.columns(2)

        with col1:
            posting_date = st.date_input(
                "Posting Date",
                value=date.today()
            )

        with col2:
            reference = st.text_input(
                "Reference",
                placeholder="Example: JE-001"
            )

        description = st.text_input(
            "Journal Description",
            placeholder="Enter transaction description"
        )

        st.markdown("### Debit Details")

        debit_account = st.selectbox(
            "Debit Account",
            options=list(account_options.keys())
        )

        st.markdown("### Credit Details")

        credit_account = st.selectbox(
            "Credit Account",
            options=list(account_options.keys()),
            index=1 if len(account_options) > 1 else 0
        )

        amount = st.number_input(
            "Transaction Amount (INR)",
            min_value=0.01,
            value=1000.00,
            step=100.00
        )

        submitted = st.form_submit_button(
            "Post Journal Entry",
            width="stretch"
        )

        if submitted:

            debit_code = account_options[debit_account]
            credit_code = account_options[credit_account]

            if debit_code == credit_code:
                st.error("Debit and credit accounts must be different.")

            elif not description.strip():
                st.error("Please enter a journal description.")

            elif not reference.strip():
                st.error("Please enter a transaction reference.")

            elif amount <= 0:
                st.error("Transaction amount must be greater than zero.")

            else:
                try:
                    document_number = (
                        "JE-" + datetime.now().strftime("%Y%m%d%H%M%S%f")
                    )

                    # Create journal header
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
                            posting_date.isoformat(),
                            "Manual",
                            reference.strip(),
                            description.strip(),
                            "Posted"
                        )
                    )

                    # Debit line
                    execute_query(
                        """
                        INSERT INTO journal_lines
                        (journal_id, account_code, debit, credit)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            journal_id,
                            debit_code,
                            round(amount, 2),
                            0
                        )
                    )

                    # Credit line
                    execute_query(
                        """
                        INSERT INTO journal_lines
                        (journal_id, account_code, debit, credit)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            journal_id,
                            credit_code,
                            0,
                            round(amount, 2)
                        )
                    )

                    st.success(
                        f"Journal entry {document_number} posted successfully."
                    )

                    st.rerun()

                except Exception as error:
                    st.error(f"Unable to post journal entry: {error}")

    st.divider()

    # --------------------------------------------------
    # JOURNAL ENTRY REGISTER
    # --------------------------------------------------

    st.subheader("Journal Entry Register")

    journal_entries = fetch_all("""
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
        GROUP BY
            je.id,
            je.document_number,
            je.posting_date,
            je.reference_type,
            je.description,
            je.status
        ORDER BY je.id DESC
    """)

    if journal_entries:

        journal_df = pd.DataFrame(journal_entries)

        journal_df["total_debit"] = journal_df["total_debit"].round(2)
        journal_df["total_credit"] = journal_df["total_credit"].round(2)

        st.dataframe(
            journal_df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No journal entries have been posted yet.")

    st.divider()

    # --------------------------------------------------
    # TRIAL BALANCE
    # --------------------------------------------------

    st.subheader("Trial Balance")

    trial_balance = fetch_all("""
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
        WHERE coa.is_active = 1
        GROUP BY
            coa.account_code,
            coa.account_name,
            coa.account_type
        ORDER BY coa.account_code
    """)

    if trial_balance:

        tb_df = pd.DataFrame(trial_balance)

        tb_df["total_debit"] = tb_df["total_debit"].round(2)
        tb_df["total_credit"] = tb_df["total_credit"].round(2)

        tb_df["balance"] = (
            tb_df["total_debit"] - tb_df["total_credit"]
        ).round(2)

        st.dataframe(
            tb_df,
            width="stretch",
            hide_index=True
        )

        total_debit = tb_df["total_debit"].sum()
        total_credit = tb_df["total_credit"].sum()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Debit",
            f"₹{total_debit:,.2f}"
        )

        col2.metric(
            "Total Credit",
            f"₹{total_credit:,.2f}"
        )

        difference = round(total_debit - total_credit, 2)

        col3.metric(
            "Difference",
            f"₹{difference:,.2f}"
        )

        if abs(difference) < 0.01:
            st.success("Trial Balance is balanced.")
        else:
            st.error("Trial Balance is not balanced.")

    else:
        st.info("Trial Balance data is not available.")