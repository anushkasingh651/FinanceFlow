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


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="FinanceFlow | Enterprise Finance",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------------------------------------------------
# GLOBAL CSS - WHITE BACKGROUND + BOLD TEXT
# ---------------------------------------------------------

st.markdown(
    """
    <style>

    /* Main application background */
    .stApp {
        background-color: #FFFFFF !important;
        color: #172033 !important;
    }

    [data-testid="stAppViewContainer"] {
        background-color: #FFFFFF !important;
    }

    [data-testid="stMain"] {
        background-color: #FFFFFF !important;
    }

    [data-testid="stMainBlockContainer"] {
        background-color: #FFFFFF !important;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E5E7EB;
    }

    [data-testid="stSidebar"] > div:first-child {
        background-color: #FFFFFF !important;
    }

    /* General text */
    html,
    body,
    [class*="css"],
    p,
    label,
    span,
    div {
        font-weight: 600;
    }

    /* Main headings */
    h1 {
        color: #111827 !important;
        font-weight: 800 !important;
        font-size: 2rem !important;
    }

    h2 {
        color: #172033 !important;
        font-weight: 800 !important;
    }

    h3 {
        color: #172033 !important;
        font-weight: 750 !important;
    }

    h4, h5, h6 {
        color: #172033 !important;
        font-weight: 700 !important;
    }

    /* Paragraphs and normal text */
    p {
        color: #374151 !important;
        font-weight: 600 !important;
    }

    /* Sidebar text */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        color: #172033 !important;
        font-weight: 700 !important;
    }

    /* Sidebar navigation */
    [data-testid="stSidebar"] [role="radiogroup"] label {
        background-color: #FFFFFF;
        border-radius: 8px;
        padding: 8px 10px;
        margin-bottom: 5px;
        font-weight: 700 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #F3F4F6;
    }

    /* Buttons */
    .stButton > button {
        background-color: #172033 !important;
        color: #FFFFFF !important;
        border: 1px solid #172033 !important;
        border-radius: 8px !important;
        font-weight: 800 !important;
        padding: 8px 18px !important;
    }

    .stButton > button:hover {
        background-color: #26364F !important;
        color: #FFFFFF !important;
        border-color: #26364F !important;
    }

    /* Input fields */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #172033 !important;
        border: 1px solid #D1D5DB !important;
        border-radius: 7px !important;
        font-weight: 600 !important;
    }

    /* Select boxes */
    [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #172033 !important;
        border-color: #D1D5DB !important;
        font-weight: 700 !important;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E5E7EB !important;
        border-radius: 10px !important;
        padding: 16px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
    }

    [data-testid="stMetricLabel"] {
        color: #4B5563 !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricValue"] {
        color: #111827 !important;
        font-weight: 800 !important;
    }

    /* Dataframes and tables */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        background-color: #FFFFFF !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab"] {
        color: #374151 !important;
        font-weight: 700 !important;
    }

    .stTabs [aria-selected="true"] {
        color: #172033 !important;
        font-weight: 800 !important;
    }

    /* Expanders */
    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E5E7EB !important;
        border-radius: 8px !important;
    }

    /* Dividers */
    hr {
        border-color: #E5E7EB !important;
    }

    /* Hide Streamlit header and controls */
    header[data-testid="stHeader"] {
        display: none !important;
    }

    [data-testid="stToolbar"] {
        display: none !important;
    }

    [data-testid="stDeployButton"] {
        display: none !important;
    }

    #MainMenu {
        visibility: hidden !important;
    }

    footer {
        visibility: hidden !important;
    }

    [data-testid="stDecoration"] {
        display: none !important;
    }

    [data-testid="stStatusWidget"] {
        display: none !important;
    }

    /* Remove unnecessary top padding */
    .block-container {
        padding-top: 1.5rem !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# DATABASE INITIALIZATION
# ---------------------------------------------------------

@st.cache_resource
def setup_database():
    initialize_database()
    return True


try:
    setup_database()

except Exception as error:
    st.error("Database initialization failed.")
    st.exception(error)
    st.stop()


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div style="
            padding: 12px 5px 20px 5px;
            border-bottom: 1px solid #E5E7EB;
        ">
            <h2 style="
                color: #111827;
                font-size: 25px;
                font-weight: 900;
                margin-bottom: 2px;
            ">
                💼 FinanceFlow
            </h2>

            <p style="
                color: #6B7280;
                font-size: 12px;
                font-weight: 700;
                margin-top: 0;
            ">
                ENTERPRISE FINANCE MANAGEMENT
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown(
        """
        <p style="
            color: #6B7280;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1px;
        ">
            MAIN MENU
        </p>
        """,
        unsafe_allow_html=True
    )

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

    selected_page = st.radio(
        "Navigation",
        list(pages.keys()),
        label_visibility="collapsed"
    )

    st.write("")
    st.write("")

    st.markdown(
        f"""
        <div style="
            background-color: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 9px;
            padding: 12px;
        ">
            <p style="
                font-size: 11px;
                color: #6B7280;
                margin-bottom: 4px;
                font-weight: 800;
            ">
                COMPANY
            </p>

            <p style="
                font-size: 14px;
                color: #111827;
                margin-bottom: 8px;
                font-weight: 800;
            ">
                {COMPANY_NAME}
            </p>

            <p style="
                font-size: 11px;
                color: #6B7280;
                margin-bottom: 3px;
                font-weight: 700;
            ">
                SYSTEM STATUS
            </p>

            <p style="
                font-size: 12px;
                color: #15803D;
                margin-bottom: 0;
                font-weight: 800;
            ">
                ● System Online
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    st.caption("FinanceFlow | Portfolio Project")
    st.caption("SAP S/4HANA-inspired Finance Simulator")


# ---------------------------------------------------------
# MAIN APPLICATION HEADER
# ---------------------------------------------------------

st.markdown(
    f"""
    <div style="
        background-color: #FFFFFF;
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
            {APP_TITLE}
        </h1>

        <p style="
            color: #6B7280;
            font-size: 14px;
            font-weight: 700;
            margin-bottom: 0;
        ">
            {APP_SUBTITLE}
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# PAGE ROUTING
# ---------------------------------------------------------

page_function = pages[selected_page]

page_function()


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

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
        FinanceFlow | Enterprise Finance Management System
        <br>
        Educational SAP S/4HANA-inspired Finance Simulator
    </div>
    """,
    unsafe_allow_html=True
)