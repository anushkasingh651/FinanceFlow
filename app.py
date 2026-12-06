import streamlit as st

from config import COMPANY_NAME
from database.db import initialize_database

from modules.dashboard import show_dashboard
from modules.general_ledger import show_general_ledger
from modules.accounts_payable import show_accounts_payable
from modules.accounts_receivable import show_accounts_receivable
from modules.billing import show_billing
from modules.payroll import show_payroll
from modules.integration import show_integration
from modules.testing import show_testing


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="FinanceFlow",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# GLOBAL DESIGN
# =====================================================

st.markdown(
    """
    <style>

    /* White application background */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background-color: #FFFFFF !important;
        color: #172033 !important;
    }

    .block-container {
        padding-top: 1.5rem !important;
    }

    /* Hide Streamlit top bar */
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDeployButton"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] {
        display: none !important;
        visibility: hidden !important;
    }

    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child {
        background-color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid #E5E7EB !important;
    }

    /* Headings */
    h1, h2, h3, h4, h5, h6 {
        color: #111827 !important;
        font-weight: 800 !important;
    }

    p, label {
        color: #374151 !important;
        font-weight: 600 !important;
    }

    /* Sidebar text */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        font-weight: 700 !important;
        color: #172033 !important;
    }

    /* Navigation */
    [data-testid="stSidebar"] [role="radiogroup"] label {
        background-color: #FFFFFF !important;
        border-radius: 8px;
        padding: 8px;
        font-weight: 700 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #F3F4F6 !important;
    }

    /* Buttons */
    .stButton > button {
        background-color: #172033 !important;
        color: #FFFFFF !important;
        border: 1px solid #172033 !important;
        border-radius: 8px !important;
        font-weight: 800 !important;
    }

    /* Inputs */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #172033 !important;
        border: 1px solid #D1D5DB !important;
        font-weight: 600 !important;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E5E7EB !important;
        border-radius: 10px !important;
        padding: 16px !important;
    }

    [data-testid="stMetricLabel"] {
        font-weight: 700 !important;
        color: #4B5563 !important;
    }

    [data-testid="stMetricValue"] {
        font-weight: 800 !important;
        color: #111827 !important;
    }

    /* Tables */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        background-color: #FFFFFF !important;
    }

    /* Expanders */
    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E5E7EB !important;
    }

    hr {
        border-color: #E5E7EB !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# DATABASE INITIALIZATION
# =====================================================

@st.cache_resource
def setup_database():
    initialize_database()
    return True


try:
    setup_database()

except Exception as error:
    st.error("FinanceFlow database initialization failed.")
    st.exception(error)
    st.stop()


# =====================================================
# NAVIGATION
# =====================================================

pages = {
    "📊 Dashboard": show_dashboard,
    "📒 General Ledger": show_general_ledger,
    "📤 Accounts Payable": show_accounts_payable,
    "📥 Accounts Receivable": show_accounts_receivable,
    "🧾 Billing Management": show_billing,
    "👥 Payroll Accounting": show_payroll,
    "🔄 Finance Integration": show_integration,
    "🛡️ Testing & Controls": show_testing
}


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        """
        <div style="
            padding: 12px 5px 15px 5px;
            border-bottom: 1px solid #E5E7EB;
        ">
            <p style="
                font-size: 11px;
                color: #6B7280;
                font-weight: 800;
                letter-spacing: 1px;
                margin-bottom: 0;
            ">
                MAIN MENU
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_page = st.radio(
        "Navigation",
        list(pages.keys()),
        label_visibility="collapsed"
    )

    st.write("")

    st.markdown(
        f"""
        <div style="
            background: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 9px;
            padding: 12px;
        ">
            <p style="
                font-size: 11px;
                color: #6B7280;
                font-weight: 800;
                margin-bottom: 5px;
            ">
                COMPANY
            </p>

            <p style="
                font-size: 14px;
                color: #111827;
                font-weight: 800;
                margin-bottom: 0;
            ">
                {COMPANY_NAME}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# MAIN HEADER - ONLY ONCE
# =====================================================

st.markdown(
    """
    <div style="
        background: #FFFFFF;
        padding: 5px 0 18px 0;
        border-bottom: 1px solid #E5E7EB;
        margin-bottom: 22px;
    ">
        <h1 style="
            color: #111827;
            font-size: 28px;
            font-weight: 900;
            margin-bottom: 5px;
        ">
            FinanceFlow
        </h1>

        <p style="
            color: #6B7280;
            font-size: 14px;
            font-weight: 700;
            margin-bottom: 0;
        ">
            Enterprise Finance Management System
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# DISPLAY SELECTED MODULE
# =====================================================

pages[selected_page]()


# =====================================================
# FOOTER
# =====================================================

st.markdown(
    """
    <br>
    <hr>

    <div style="
        text-align: center;
        color: #9CA3AF;
        font-size: 11px;
        font-weight: 700;
        padding: 8px;
    ">
        Educational SAP S/4HANA-inspired Finance Simulator
    </div>
    """,
    unsafe_allow_html=True
)