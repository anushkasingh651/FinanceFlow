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


st.set_page_config(
    page_title="FinanceFlow",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown(
    """
    <style>
    .stApp {
        background-color: #ffffff;
        color: #172033;
    }

    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e5e7eb;
    }

    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDeployButton"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }

    h1, h2, h3, h4, p, label, span {
        color: #172033;
    }

    h1, h2, h3 {
        font-weight: 800 !important;
    }

    [data-testid="stMetricValue"] {
        font-weight: 800;
        color: #172033;
    }

    div.stButton > button {
        font-weight: 700;
        border-radius: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


@st.cache_resource
def setup_database():
    initialize_database()
    return True


try:
    setup_database()
except Exception as error:
    st.error("FinanceFlow could not initialize its database.")
    st.exception(error)
    st.stop()


st.sidebar.title("MAIN MENU")
st.sidebar.caption(COMPANY_NAME)

pages = {
    "Dashboard": show_dashboard,
    "General Ledger": show_general_ledger,
    "Accounts Payable": show_accounts_payable,
    "Accounts Receivable": show_accounts_receivable,
    "Billing Management": show_billing,
    "Payroll Accounting": show_payroll,
    "Finance Integration": show_integration,
    "Testing & Controls": show_testing,
}

selected_page = st.sidebar.radio(
    "Navigate",
    list(pages.keys())
)

st.title("FinanceFlow")
st.caption("Enterprise Finance Management System")

st.divider()

pages[selected_page]()