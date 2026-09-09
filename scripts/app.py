import streamlit as st
import pandas as pd
import plotly.express as px

from PIL import Image
from ai_insights import generate_ai_summary, detect_anomalies, describe_anomalies

# --- Color palette ---
ACCENT = "#22c55e"       # green - primary accent
ACCENT_2 = "#38bdf8"     # blue - secondary accent
WARN = "#f97316"         # orange - anomalies
CHART_COLORS = ["#22c55e", "#38bdf8", "#a78bfa", "#f97316", "#f472b6", "#eab308", "#2dd4bf", "#f43f5e"]

CUSTOM_CSS = f"""
<style>
/* Page header banner */
.app-header {{
    background: linear-gradient(135deg, rgba(34,197,94,0.16), rgba(56,189,248,0.10));
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 16px;
    padding: 22px 28px;
    margin-bottom: 22px;
}}
.app-header h1 {{
    margin: 0;
    font-size: 2rem;
}}
.app-header p {{
    margin: 4px 0 0 0;
    color: #94a3b8;
    font-size: 1.02rem;
}}

/* Metric cards */
[data-testid="stMetric"] {{
    background: linear-gradient(135deg, rgba(34,197,94,0.12), rgba(56,189,248,0.08));
    border: 1px solid rgba(148,163,184,0.2);
    border-radius: 14px;
    padding: 16px 18px;
}}
[data-testid="stMetricValue"] {{
    color: {ACCENT};
    font-size: 1.6rem;
}}
[data-testid="stMetricLabel"] {{
    color: #94a3b8;
}}

/* Tabs */
.stTabs [data-baseweb="tab"] {{
    font-weight: 600;
    font-size: 0.98rem;
}}

/* Section cards */
.section-card {{
    background: rgba(30,41,59,0.5);
    border: 1px solid rgba(148,163,184,0.12);
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 18px;
}}

/* Feature / step cards on Home */
.feature-card {{
    background: rgba(30,41,59,0.55);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 14px;
    padding: 18px 16px;
    height: 100%;
}}
.feature-card h4 {{
    margin: 0 0 6px 0;
}}
.feature-card p {{
    margin: 0;
    color: #94a3b8;
    font-size: 0.92rem;
}}
.step-badge {{
    display: inline-block;
    background: {ACCENT};
    color: #0f172a;
    font-weight: 700;
    border-radius: 999px;
    width: 26px;
    height: 26px;
    text-align: center;
    line-height: 26px;
    margin-right: 8px;
}}
.tech-pill {{
    display: inline-block;
    background: rgba(148,163,184,0.12);
    border: 1px solid rgba(148,163,184,0.2);
    border-radius: 999px;
    padding: 4px 12px;
    margin: 3px;
    font-size: 0.85rem;
    color: #cbd5e1;
}}

/* AI summary box */
.ai-summary-box {{
    background: linear-gradient(135deg, rgba(34,197,94,0.10), rgba(167,139,250,0.10));
    border-left: 4px solid {ACCENT};
    border-radius: 10px;
    padding: 18px 22px;
    margin-bottom: 8px;
    font-size: 1.05rem;
    line-height: 1.6;
}}

/* Anomaly headline */
.anomaly-line {{
    border-left: 4px solid {WARN};
    background: rgba(249,115,22,0.10);
    border-radius: 10px;
    padding: 14px 18px;
    font-size: 1.02rem;
    margin-bottom: 10px;
}}
.anomaly-line-ok {{
    border-left: 4px solid {ACCENT};
    background: rgba(34,197,94,0.10);
    border-radius: 10px;
    padding: 14px 18px;
    font-size: 1.02rem;
    margin-bottom: 10px;
}}

/* Credits card on Documentation */
.credit-card {{
    background: rgba(30,41,59,0.55);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 14px;
}}
.credit-card a {{
    color: {ACCENT_2};
}}
</style>
"""

FEATURES = [
    ("📁", "Upload & Clean", "Drop in a CSV export and the app cleans and structures it automatically."),
    ("📊", "Visual Dashboard", "Category breakdowns, trends over time, and pie/area charts, filterable by account."),
    ("💬", "AI Spending Summary", "A plain-English digest of where your money went, no jargon."),
    ("🚨", "Unusual Transaction Check", "Flags purchases that look abnormally large compared to the rest."),
]

FAQ = [
    ("What CSV format do I need?",
     "Any file with a date, amount, and category column works. If it also has a 'type' column (Income/Expense) or an 'account' column, the app uses those too — but they're optional."),
    ("Is my data uploaded anywhere?",
     "No. Everything runs in your own browser session — the file is only held in memory for that session and isn't stored on a server."),
    ("Do I need an API key for AI Insights?",
     "No. Without a GROQ_API_KEY, the app falls back to a built-in, rule-based summary. Setting the key just makes the wording more natural (LLaMA 3 via Groq)."),
    ("Why was a transaction flagged as unusual?",
     "It's simply a statistical outlier — a purchase that's much bigger than your typical spending in this file. It's not a judgment, just a heads-up worth a second look."),
]

REFERENCES = [
    ("Streamlit docs", "https://docs.streamlit.io"),
    ("Plotly Express docs", "https://plotly.com/python/plotly-express/"),
    ("Pandas docs", "https://pandas.pydata.org/docs/"),
    ("Groq API docs (LLaMA 3)", "https://console.groq.com/docs"),
    ("Original project — vinzalfaro/personal-finance-dashboard", "https://github.com/vinzalfaro/personal-finance-dashboard"),
]

# --- Functions ---

def transform(df):
    df['processed_amount'] = df['amount'] * 1

    # Some CSV formats (e.g. Date/Category/Description/Amount/Type) keep
    # Amount always positive and use a 'type' column (Income/Expense) to
    # tell them apart, instead of a signed amount. Normalize the sign here
    # so the rest of the app (and AI Insights) can always rely on
    # negative = expense, positive = income.
    if 'type' in df.columns:
        type_lower = df['type'].astype(str).str.strip().str.lower()
        is_expense = type_lower.isin(['expense', 'expenses', 'debit', 'withdrawal'])
        is_income = type_lower.isin(['income', 'credit', 'deposit'])
        df.loc[is_expense, 'processed_amount'] = -df.loc[is_expense, 'processed_amount'].abs()
        df.loc[is_income, 'processed_amount'] = df.loc[is_income, 'processed_amount'].abs()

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

    st.markdown(
        """
        <div class="app-header">
            <h1>💰 Personal Finance Dashboard</h1>
            <p>Upload your spending, see where it goes, and get simple AI-powered insights — no finance jargon.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["🏠 Home", "📁 Data", "📊 Dashboard", "🤖 AI Insights", "📘 Documentation"]
    )

    # Sidebar Filters - account filter only shown when the uploaded data
    # actually has an 'account' column; otherwise it's skipped entirely
    # instead of blocking the dashboard.
    with st.sidebar:
        st.header('🔎 Filters')

        has_account_col = (
            "cleaned_transactions" in st.session_state
            and 'account' in st.session_state["cleaned_transactions"].columns
        )

        if has_account_col:
            account_values = sorted(
                st.session_state["cleaned_transactions"]['account'].dropna().unique().tolist()
            )
            selected_accounts = st.multiselect(
                'Show transactions from:', account_values, default=account_values
            )
        else:
            selected_accounts = None
            st.caption("No accounts found in your data — showing everything.")

        view = st.radio("Group spending by:", ["monthly", "weekly", "daily"], index=1, horizontal=True)

    # --- Home Tab ---
    with tab1:
        st.subheader('What this does')
        st.markdown("""
                    Upload a CSV of your transactions (from Bluecoins, a bank export, or any similar file)
                    and this dashboard turns it into easy-to-read charts, plus a plain-English AI summary
                    of your spending and a heads-up on any unusually large purchases.
                    """)
        try:
            personal_finance = Image.open('images/finance.jpg')
            st.image(personal_finance, caption='Source: LittlePigPower/Shutterstock.com', use_container_width=True)
        except FileNotFoundError:
            st.warning("Image not found")

        st.write("")
        st.subheader('Features')
        cols = st.columns(4)
        for col, (icon, title, desc) in zip(cols, FEATURES):
            with col:
                st.markdown(
                    f'<div class="feature-card"><h4>{icon} {title}</h4><p>{desc}</p></div>',
                    unsafe_allow_html=True,
                )

        st.write("")
        st.subheader('How to use it')
        steps = [
            "Upload your CSV in the 📁 Data tab.",
            "Click Generate Dashboard.",
            "Explore charts in 📊 Dashboard, filter by account or time period.",
            "Check 🤖 AI Insights for a plain-English summary and an unusual-purchase check.",
        ]
        for i, step in enumerate(steps, start=1):
            st.markdown(f'<span class="step-badge">{i}</span> {step}', unsafe_allow_html=True)

        st.write("")
        st.subheader('Built with')
        st.markdown(
            "".join(f'<span class="tech-pill">{t}</span>' for t in
                     ["Python", "Streamlit", "Pandas", "Plotly", "Groq API (LLaMA 3)", "SQLAlchemy", "PostgreSQL", "Docker"]),
            unsafe_allow_html=True,
        )

        st.write("")
        st.subheader('Frequently asked')
        for q, a in FAQ:
            with st.expander(q):
                st.write(a)

    # --- Data Tab ---
    with tab2:
        st.title("Upload your transactions")

        uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

        if uploaded_file:
            raw_transactions = pd.read_csv(uploaded_file)
            raw_transactions.columns = raw_transactions.columns.str.strip().str.lower().str.replace(' ', '_')

            cleaned_transactions = transform(raw_transactions)

            st.session_state["raw_transactions"] = raw_transactions
            st.session_state["cleaned_transactions"] = cleaned_transactions

            st.success("✅ Data uploaded — you're good to go!")

            with st.expander('📄 Raw data'):
                st.dataframe(raw_transactions)

            with st.expander('🧹 Cleaned data'):
                st.dataframe(cleaned_transactions)

            with st.expander('🏦 By account'):
                accounts_data = create_accounts_data(cleaned_transactions)
                st.dataframe(accounts_data)

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Generate Dashboard", use_container_width=True):
                    st.session_state["dashboard_ready"] = True
                    st.success("Dashboard is ready — check the 📊 Dashboard tab!")
            with col_b:
                if st.button("Clear Data", use_container_width=True):
                    st.session_state.pop("raw_transactions", None)
                    st.session_state.pop("cleaned_transactions", None)
                    st.session_state.pop("dashboard_ready", None)

    # --- Dashboard Tab ---
    with tab3:
        st.title("Your Dashboard")

        if st.session_state.get("dashboard_ready", False):
            if "cleaned_transactions" in st.session_state:
                df = st.session_state["cleaned_transactions"]

                if 'account' in df.columns and selected_accounts is not None:
                    df = df[df['account'].isin(selected_accounts)]

                if 'category' in df.columns:
                    # --- Summary metric cards ---
                    total_spent = df['processed_amount'].sum()
                    avg_txn = df['processed_amount'].mean()
                    txn_count = len(df)
                    c1, c2, c3 = st.columns(3)
                    c1.metric("💵 Total Amount", f"{total_spent:,.2f}")
                    c2.metric("🧾 Transactions", f"{txn_count}")
                    c3.metric("📊 Avg. Transaction", f"{avg_txn:,.2f}")

                    st.write("")

                    # --- Total Amount by Category ---
                    st.subheader("Where your money went")
                    total_by_category = df.groupby('category')['processed_amount'].sum().reset_index()
                    st.plotly_chart(
                        px.bar(total_by_category, x='category', y='processed_amount',
                               color='category', color_discrete_sequence=CHART_COLORS),
                        use_container_width=True
                    )

                    # --- Spending Over Time ---
                    st.subheader("Spending over time")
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

                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("Spending by category")
                        pie_data = total_by_category.set_index('category')
                        st.plotly_chart(
                            px.pie(pie_data, values='processed_amount', names=pie_data.index,
                                   color_discrete_sequence=CHART_COLORS),
                            use_container_width=True
                        )
                    with col2:
                        st.subheader("Spending trend")
                        st.plotly_chart(
                            px.area(spending_over_time, x='period', y='processed_amount',
                                    color_discrete_sequence=[ACCENT]),
                            use_container_width=True
                        )

                else:
                    st.warning("⚠️ This file doesn't have a 'category' column — please upload a valid file.")
            else:
                st.warning("⚠️ Please upload your transactions file first!")
        else:
            st.info("⚠️ Head to the Data tab and click **Generate Dashboard** first.")

    # --- AI Insights Tab ---
    with tab4:
        st.title("Your AI Insights")

        if "cleaned_transactions" in st.session_state:
            df = st.session_state["cleaned_transactions"]

            st.subheader("💬 In plain English")
            with st.spinner("Thinking about your spending..."):
                summary = generate_ai_summary(df)
            st.markdown(f'<div class="ai-summary-box">{summary}</div>', unsafe_allow_html=True)
            st.caption("Uses Groq (LLaMA 3) when a GROQ_API_KEY is set — otherwise a built-in summary.")

            st.write("")
            st.subheader("🚨 Anything unusual?")
            anomalies = detect_anomalies(df)
            headline = describe_anomalies(anomalies, df)

            if anomalies.empty:
                st.markdown(f'<div class="anomaly-line-ok">✅ {headline}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="anomaly-line">⚠️ {headline}</div>', unsafe_allow_html=True)
                with st.expander("See the details"):
                    display_cols = [c for c in ['title', 'item', 'description', 'category', 'processed_amount'] if c in anomalies.columns]
                    st.dataframe(anomalies[display_cols] if display_cols else anomalies, use_container_width=True)
        else:
            st.info("⚠️ Upload your transactions in the Data tab first!")

    # --- Documentation Tab ---
    with tab5:
        st.subheader('Architecture diagram')
        try:
            architecture_diagram = Image.open('images/Architecture Diagram.jpg')
            st.image(architecture_diagram)
        except FileNotFoundError:
            st.warning("Architecture Diagram image not found.")

        st.subheader('How it works')
        try:
            workflow_diagram = Image.open('images/workflow.png')
            st.image(workflow_diagram)
        except FileNotFoundError:
            st.warning("Workflow diagram image not found.")

        st.write("")
        st.subheader('Under the hood: AI Insights')
        st.markdown("""
                    - **Spending summary** — built-in by default (no setup needed); if a `GROQ_API_KEY` environment
                      variable is set, it instead asks Groq's LLaMA 3 model to phrase the same numbers more naturally.
                    - **Unusual transaction check** — looks at every expense in the file and flags the ones that are
                      statistically far from the average (a simple z-score check), rather than comparing tiny
                      per-category groups which tend to be unreliable.
                    - Income and expenses are told apart either by the sign of the amount, or by a `type` column
                      (Income/Expense) if the amount is always positive.
                    """)

        st.write("")
        st.subheader('References & further reading')
        for name, url in REFERENCES:
            st.markdown(f"- [{name}]({url})")

        st.write("")
        st.subheader('About / Credits')
        st.markdown(
            """
            <div class="credit-card">
            AI Insights features, dark theme, and UI restyling by
            <b>Salman Khan (Sallu)</b> — CS student, competitive programmer, and full-stack developer.
            <br>
            🔗 GitHub: <a href="https://github.com/SalmanKhan123-dev" target="_blank">SalmanKhan123-dev</a><br>
            🔗 Portfolio: <a href="https://github.com/SalmanKhan123-dev/Portfolio" target="_blank">SalmanKhan123-dev/Portfolio</a><br>
            ✉️ Contact: khansalmanacc@gmail.com
            </div>
            """,
            unsafe_allow_html=True,
        )

# --- Run App ---
if __name__ == "__main__":
    main()