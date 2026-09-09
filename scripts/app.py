import streamlit as st
import pandas as pd
import plotly.express as px

from PIL import Image
from ai_insights import generate_ai_summary, detect_anomalies

# --- Color palette ---
ACCENT = "#22c55e"       # green - primary accent
ACCENT_2 = "#38bdf8"     # blue - secondary accent
WARN = "#f97316"         # orange - anomalies
CHART_COLORS = ["#22c55e", "#38bdf8", "#a78bfa", "#f97316", "#f472b6", "#eab308", "#2dd4bf", "#f43f5e"]

CUSTOM_CSS = f"""
<style>
[data-testid="stMetric"] {{
    background: linear-gradient(135deg, rgba(34,197,94,0.12), rgba(56,189,248,0.08));
    border: 1px solid rgba(148,163,184,0.2);
    border-radius: 12px;
    padding: 14px 16px;
}}
[data-testid="stMetricValue"] {{
    color: {ACCENT};
}}
.stTabs [data-baseweb="tab"] {{
    font-weight: 600;
}}
.ai-summary-box {{
    background: linear-gradient(135deg, rgba(34,197,94,0.10), rgba(167,139,250,0.10));
    border-left: 4px solid {ACCENT};
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 12px;
}}
</style>
"""

# --- Functions ---

def transform(df):
    df['processed_amount'] = df['amount'] * 1
    return df

def create_accounts_data(df):
    df['date'] = pd.to_datetime(df['date'])
    accounts = df.groupby('date').agg({'amount': 'sum'}).reset_index()
    accounts = accounts.rename(columns={'amount': 'daily_amount'})
    return accounts

# --- Main App ---

def main():
    st.set_page_config(page_title="Personal Finance Dashboard", page_icon="💰", layout="wide")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    st.title("💰 Personal Finance Dashboard")

    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Home", "Data", "Dashboard", "AI Insights", "Documentation"])

    # Sidebar Filters
    with st.sidebar:
        st.header('Filters')
        account_options = ['binance', 'gcash', 'grabpay', 'maya', 'ronin', 'seabank', 'shopeepay', 'unionbank', 'wallet', 'net_worth']
        selected_accounts = st.multiselect('Select accounts to display:', account_options, default=['net_worth'])
        view = st.radio("Select view:", ["monthly", "weekly", "daily"], index=1, horizontal=True)

    # --- Home Tab ---
    with tab1:
        with st.container():
            st.subheader('Project Overview')
            st.markdown("""
                        The Personal Finance Dashboard extracts expenditure data from Bluecoins and creates a dashboard to aid in budgeting and financial management.
                        Bluecoins is an expense tracking app that allows export of data in CSV format. The Personal Finance Dashboard takes this file or
                        any other file with the same CSV format to generate analytics — plus AI-generated spending summaries and anomaly detection.
                        """)
            try:
                personal_finance = Image.open('images/finance.jpg')
                st.image(personal_finance, caption='Source: LittlePigPower/Shutterstock.com', use_container_width=True)
            except FileNotFoundError:
                st.warning("Image not found")

        with st.container():
            st.subheader('Get Started')
            st.markdown("""
                        To use the app, kindly follow these instructions:

                        1. Export transactions data from Bluecoins app. This will create a file called 'transactions_list.csv'.
                        2. Go to the 'Data' tab and upload the file. The dashboard is created automatically once the file is uploaded. Dataframes containing raw and
                        derived data are also shown. You can explore the data by clicking on the expanders.
                        3. Go to the 'Dashboard' tab and explore the charts. Use the filters on the left sidebar to show specific plots or views.
                        4. Go to the 'AI Insights' tab for an AI-generated summary of your spending and flagged unusual transactions.
                        """)

    # --- Data Tab ---
    with tab2:
        st.title("Upload your transactions file")

        uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

        if uploaded_file:
            raw_transactions = pd.read_csv(uploaded_file)
            raw_transactions.columns = raw_transactions.columns.str.strip().str.lower().str.replace(' ', '_')

            cleaned_transactions = transform(raw_transactions)

            st.session_state["raw_transactions"] = raw_transactions
            st.session_state["cleaned_transactions"] = cleaned_transactions

            st.success("Data uploaded and cleaned!")

            with st.expander('Raw Transactions Data'):
                st.dataframe(raw_transactions)

            with st.expander('Cleaned Transactions Data'):
                st.dataframe(cleaned_transactions)

            with st.expander('Accounts Data'):
                accounts_data = create_accounts_data(cleaned_transactions)
                st.dataframe(accounts_data)

            if st.button("Generate Dashboard"):
                st.session_state["dashboard_ready"] = True
                st.success("Dashboard is ready! Go to the Dashboard tab ✅")

            if st.button("Clear Data"):
                st.session_state.pop("raw_transactions", None)
                st.session_state.pop("cleaned_transactions", None)
                st.session_state.pop("dashboard_ready", None)

    # --- Dashboard Tab ---
    with tab3:
        st.title("Dashboard")

        if st.session_state.get("dashboard_ready", False):
            if "cleaned_transactions" in st.session_state:
                df = st.session_state["cleaned_transactions"]

                if 'account' in df.columns:
                    df = df[df['account'].isin(selected_accounts)]

                    # --- Summary metric cards ---
                    total_spent = df['processed_amount'].sum()
                    avg_txn = df['processed_amount'].mean()
                    txn_count = len(df)
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Total Amount", f"{total_spent:,.2f}")
                    c2.metric("Transactions", f"{txn_count}")
                    c3.metric("Avg. Transaction", f"{avg_txn:,.2f}")

                    # --- Total Amount by Category ---
                    st.subheader("Total Amount by Category")
                    total_by_category = df.groupby('category')['processed_amount'].sum().reset_index()
                    st.plotly_chart(
                        px.bar(total_by_category, x='category', y='processed_amount',
                               color='category', color_discrete_sequence=CHART_COLORS),
                        use_container_width=True
                    )

                    # --- Spending Over Time ---
                    st.subheader("Spending Over Time")
                    if view == "daily":
                        df['period'] = df['date'].dt.to_period('D')
                    elif view == "weekly":
                        df['period'] = df['date'].dt.to_period('W')
                    else:
                        df['period'] = df['date'].dt.to_period('M')

                    spending_over_time = df.groupby('period')['processed_amount'].sum().reset_index()
                    spending_over_time['period'] = spending_over_time['period'].astype(str)
                    st.plotly_chart(
                        px.line(spending_over_time, x='period', y='processed_amount', markers=True,
                                color_discrete_sequence=[ACCENT_2]),
                        use_container_width=True
                    )

                    # --- New Graphs! ---
                    st.subheader("Category Distribution (Pie Chart)")
                    pie_data = total_by_category.set_index('category')
                    st.plotly_chart(
                        px.pie(pie_data, values='processed_amount', names=pie_data.index,
                               title='Spending by Category', color_discrete_sequence=CHART_COLORS),
                        use_container_width=True
                    )

                    st.subheader("Spending Trend (Area Chart)")
                    st.plotly_chart(
                        px.area(spending_over_time, x='period', y='processed_amount',
                                color_discrete_sequence=[ACCENT]),
                        use_container_width=True
                    )

                else:
                    st.warning("⚠️ The uploaded file does not have an 'account' column. Please upload a valid file!")
            else:
                st.warning("⚠️ Please upload your transactions file first!")
        else:
            st.info("⚠️ Please generate the dashboard from the Data tab first!")

    # --- AI Insights Tab ---
    with tab4:
        st.title("🤖 AI Insights")

        if "cleaned_transactions" in st.session_state:
            df = st.session_state["cleaned_transactions"]

            st.subheader("AI Spending Summary")
            with st.spinner("Generating summary..."):
                summary = generate_ai_summary(df)
            st.markdown(f'<div class="ai-summary-box">{summary}</div>', unsafe_allow_html=True)
            st.caption("Uses Groq (LLaMA 3) when GROQ_API_KEY is set — otherwise a rule-based summary.")

            st.subheader("Unusual Transaction Detector")
            anomalies = detect_anomalies(df)
            if anomalies.empty:
                st.success("No unusual transactions detected for the current data.")
            else:
                st.warning(f"⚠️ {len(anomalies)} unusual transaction(s) flagged (statistical outliers by category).")
                st.dataframe(anomalies)
        else:
            st.info("⚠️ Please upload your transactions file in the Data tab first!")

    # --- Documentation Tab ---
    with tab5:
        st.subheader('Architecture Diagram')
        try:
            architecture_diagram = Image.open('images/Architecture Diagram.jpg')
            st.image(architecture_diagram)
        except FileNotFoundError:
            st.warning("Architecture Diagram image not found.")

        st.subheader('How It Works')
        try:
            workflow_diagram = Image.open('images/workflow.png')
            st.image(workflow_diagram)
        except FileNotFoundError:
            st.warning("Workflow diagram image not found.")

# --- Run App ---
if __name__ == "__main__":
    main()