import streamlit as st

from config import APP_TITLE, APP_SUBTITLE, COMPANY_NAME
from database.db import initialize_database

from modules.dashboard import show_dashboard
from modules.general_ledger import show_general_ledger
from modules.accounts_payable import show_accounts_payable
from modules.accounts_receivable import show_accounts_receivable
from modules.billing import show_billing
from modules.payroll import show_payroll
from modules.integration import show_integration
from modules.testing import show_testing


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title=f"{APP_TITLE} | Enterprise Finance",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

initialize_database()


# --------------------------------------------------
# CUSTOM CSS
# WHITE BACKGROUND + BOLD BLACK TEXT
# --------------------------------------------------

st.markdown("""
<style>

/* Application background */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #FFFFFF !important;
    color: #111111 !important;
}

/* Typography */
html, body, p, label, span {
    font-family: Arial, sans-serif;
}

/* Headings */
h1, h2, h3, h4, h5, h6 {
    color: #111111 !important;
    font-weight: 800 !important;
}

/* Text */
p, label {
    color: #222222;
    font-weight: 600;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #E5E7EB;
}

section[data-testid="stSidebar"] * {
    color: #111111 !important;
}

section[data-testid="stSidebar"] label {
    font-weight: 700 !important;
}

/* Sidebar navigation */
section[data-testid="stSidebar"] [role="radiogroup"] label {
    background-color: #FFFFFF;
    border-radius: 7px;
    padding: 8px 10px;
    margin-bottom: 5px;
    font-weight: 700 !important;
}

/* Buttons */
.stButton > button {
    background-color: #FFFFFF;
    color: #111111;
    border: 1px solid #D1D5DB;
    border-radius: 8px;
    font-weight: 800;
    padding: 8px 18px;
}

.stButton > button:hover {
    background-color: #F3F4F6;
    border-color: #111111;
    color: #000000;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: #FFFFFF;
    color: #111111;
    border: 1px solid #D1D5DB;
    border-radius: 7px;
    font-weight: 600;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    background-color: #FFFFFF;
    color: #111111;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    padding: 18px;
}

[data-testid="stMetricLabel"] {
    color: #333333 !important;
    font-weight: 700 !important;
}

[data-testid="stMetricValue"] {
    color: #000000 !important;
    font-weight: 800 !important;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
}

/* Tables */
[data-testid="stTable"] {
    background-color: #FFFFFF;
    color: #111111;
}

/* Expanders */
[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 8px;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 8px;
}

/* Dividers */
hr {
    border-color: #E5E7EB;
}

/* FinanceFlow header */
.finance-header {
    background-color: #FFFFFF;
    padding: 5px 0 15px 0;
    border-bottom: 2px solid #E5E7EB;
    margin-bottom: 20px;
}

.finance-title {
    color: #000000;
    font-size: 30px;
    font-weight: 900;
    margin-bottom: 3px;
}

.finance-subtitle {
    color: #555555;
    font-size: 14px;
    font-weight: 600;
}

/* Footer */
.finance-footer {
    border-top: 1px solid #E5E7EB;
    padding-top: 12px;
    margin-top: 35px;
    color: #666666;
    font-size: 12px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("""
    <div style="padding: 10px 0 20px 0;">
        <h1 style="font-size:27px; font-weight:900; margin-bottom:0;">
            💼 FinanceFlow
        </h1>
        <p style="font-size:12px; font-weight:700; color:#666666;">
            ENTERPRISE FINANCE SYSTEM
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### NAVIGATION")

    pages = [
        "Dashboard",
        "General Ledger",
        "Accounts Payable",
        "Accounts Receivable",
        "Billing Management",
        "Payroll Accounting",
        "Finance Integration",
        "Testing & Controls"
    ]

    selected_page = st.radio(
        "Select Module",
        pages,
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### COMPANY INFORMATION")

    st.markdown(f"""
    **Company:** {COMPANY_NAME}

    **Company Code:** ABC1

    **Currency:** INR

    **System:** FinanceFlow Simulator
    """)

    st.divider()

    st.caption("Version 1.0.0")
    st.caption("Independent Finance Process Simulator")


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(f"""
<div class="finance-header">
    <div class="finance-title">{APP_TITLE}</div>
    <div class="finance-subtitle">{APP_SUBTITLE}</div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PAGE ROUTING
# --------------------------------------------------

if selected_page == "Dashboard":
    show_dashboard()

elif selected_page == "General Ledger":
    show_general_ledger()

elif selected_page == "Accounts Payable":
    show_accounts_payable()

elif selected_page == "Accounts Receivable":
    show_accounts_receivable()

elif selected_page == "Billing Management":
    show_billing()

elif selected_page == "Payroll Accounting":
    show_payroll()

elif selected_page == "Finance Integration":
    show_integration()

elif selected_page == "Testing & Controls":
    show_testing()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="finance-footer">
    FinanceFlow | Enterprise Finance Process Simulator
    <br>
    Built with Python, Streamlit, SQLite and SQL
    <br>
    Educational portfolio project. Not an actual SAP system.
</div>
""", unsafe_allow_html=True)