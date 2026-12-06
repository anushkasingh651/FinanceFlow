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
    page_title="FinanceFlow | Enterprise Finance",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# HIDE STREAMLIT DEFAULT TOP BAR AND FOOTER
# --------------------------------------------------

st.markdown(
    """
    <style>

    /* Hide Streamlit header */
    header[data-testid="stHeader"] {
        display: none !important;
    }

    /* Hide toolbar */
    [data-testid="stToolbar"] {
        display: none !important;
    }

    /* Hide Deploy button */
    [data-testid="stDeployButton"] {
        display: none !important;
    }

    /* Hide Main Menu */
    #MainMenu {
        visibility: hidden !important;
    }

    /* Hide footer */
    footer {
        visibility: hidden !important;
    }

    /* Hide Streamlit decoration */
    [data-testid="stDecoration"] {
        display: none !important;
    }

    /* Hide status widget */
    [data-testid="stStatusWidget"] {
        display: none !important;
    }

    /* Main application background */
    .stApp {
        background-color: #FFFFFF;
        color: #172033;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E5E7EB;
    }

    section[data-testid="stSidebar"] * {
        color: #172033;
    }

    /* Main headings */
    h1, h2, h3 {
        color: #111827 !important;
        font-weight: 700 !important;
    }

    /* Paragraphs */
    p, label, span {
        color: #374151;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
    }

    /* Buttons */
    .stButton > button {
        background-color: #172554;
        color: #FFFFFF !important;
        border: none;
        border-radius: 7px;
        padding: 8px 18px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background-color: #1E40AF;
        color: #FFFFFF !important;
        border: none;
    }

    /* Input fields */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stSelectbox div[data-baseweb="select"] {
        border-radius: 7px;
    }

    /* Dataframes */
    [data-testid="stDataFrame"] {
        border: 1px solid #E5E7EB;
        border-radius: 8px;
    }

    /* Horizontal separators */
    hr {
        border-color: #E5E7EB;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# INITIALIZE DATABASE
# --------------------------------------------------

initialize_database()


# --------------------------------------------------
# SIDEBAR BRANDING
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 12px 4px 20px 4px;">

            <h1 style="
                font-size: 29px;
                font-weight: 800;
                color: #172554;
                margin-bottom: 0;
            ">
                FinanceFlow
            </h1>

            <p style="
                font-size: 12px;
                color: #64748B;
                margin-top: 4px;
            ">
                ENTERPRISE FINANCE MANAGEMENT
            </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        """
        <p style="
            font-size: 11px;
            font-weight: 700;
            color: #64748B;
            letter-spacing: 1px;
        ">
            MAIN MENU
        </p>
        """,
        unsafe_allow_html=True
    )

    selected_page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "General Ledger",
            "Accounts Payable",
            "Accounts Receivable",
            "Billing Management",
            "Payroll Accounting",
            "Finance Integration",
            "Testing & Controls"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        f"""
        <div style="
            padding: 10px;
            background-color: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 8px;
        ">
            <p style="
                font-size: 11px;
                color: #64748B;
                margin-bottom: 4px;
            ">
                COMPANY
            </p>

            <p style="
                font-size: 14px;
                font-weight: 700;
                color: #172033;
                margin-bottom: 0;
            ">
                {COMPANY_NAME}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# MAIN APPLICATION HEADER
# --------------------------------------------------

st.markdown(
    f"""
    <div style="
        padding-bottom: 15px;
        border-bottom: 1px solid #E5E7EB;
        margin-bottom: 25px;
    ">
        <h1 style="
            font-size: 30px;
            color: #111827;
            margin-bottom: 5px;
        ">
            {selected_page}
        </h1>

        <p style="
            font-size: 14px;
            color: #64748B;
            margin-bottom: 0;
        ">
            {APP_SUBTITLE}
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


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
# APPLICATION FOOTER
# --------------------------------------------------

st.markdown(
    """
    <br>
    <hr>

    <div style="
        text-align: center;
        padding: 12px;
        color: #94A3B8;
        font-size: 11px;
    ">
        FinanceFlow | Enterprise Finance & SAP FI Process Simulator
        <br>
        Educational demonstration project. Not an actual SAP product.
    </div>
    """,
    unsafe_allow_html=True
)