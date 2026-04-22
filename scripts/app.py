

import streamlit as st
import pandas as pd
import plotly.express as px

from PIL import Image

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
    st.title("Personal Finance Dashboard")

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Home", "Data", "Dashboard", "Documentation"])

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
                        any other file with the same CSV format to generate analytics.
                        """ )
            try:
                personal_finance = Image.open('images/finance.jpg')
                st.image(personal_finance, caption='Source: LittlePigPower/Shutterstock.com', use_container_width=True)
            except FileNotFoundError:
                st.warning(f"Image not found")

        with st.container():
            st.subheader('Motivation Behind the Project')
            st.markdown("""
                        I’ve been using the Bluecoins app to track my expenses for over a year now, and using my recorded data, I want to gain insights about my expenditure. 
                        Some of the questions I aim to answer are as follows:

                        1. Where am I spending the most?
                        2. What should be my daily, weekly, and monthly budget based on my spending patterns?
                        3. Where do most of my money come from?
                        4. What are my most preferred payment and receiving methods?
                        5. How much money comes in and out of my accounts over time?

                        In addition, I wanted to apply what I’ve learned in programming so far. This covers Python (Pandas, SQLAlchemy, Plotly, Streamlit), 
                        SQL (relational databases, how to write queries), Git workflow, project management and documentation.
                        """ )
            try:
                architecture_diagram = Image.open('images/Architecture Diagram.jpg')
                st.image(architecture_diagram, caption='Technologies used', use_container_width=True)
            except FileNotFoundError:
                st.warning(f"Image not found")

        with st.container():
            st.subheader('Get Started')
            st.markdown("""
                        To use the app, kindly follow these instructions:

                        1. Export transactions data from Bluecoins app. This will create a file called ‘transactions_list.csv’.
                        2. Go to the ‘Data’ tab and upload the file. The dashboard is created automatically once the file is uploaded. Dataframes containing raw and
                        derived data are also shown. You can explore the data by clicking on the expanders.
                        3. Go to the ‘Dashboard’ tab and explore the charts. Use the filters on the left sidebar to show specific plots or views.
                        """ )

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

                    # --- Total Amount by Category ---
                    st.subheader("Total Amount by Category")
                    total_by_category = df.groupby('category')['processed_amount'].sum().reset_index()
                    st.bar_chart(data=total_by_category, x='category', y='processed_amount')

                    # --- Spending Over Time ---
                    st.subheader("Spending Over Time")
                    if view == "daily":
                        df['period'] = df['date'].dt.to_period('D')
                    elif view == "weekly":
                        df['period'] = df['date'].dt.to_period('W')
                    else:
                        df['period'] = df['date'].dt.to_period('M')

                    spending_over_time = df.groupby('period')['processed_amount'].sum().reset_index()
                    st.line_chart(data=spending_over_time, x='period', y='processed_amount')

                    # --- New Graphs! ---
                    st.subheader("Category Distribution (Pie Chart)")
                    pie_data = total_by_category.set_index('category')
                    st.plotly_chart(px.pie(pie_data, values='processed_amount', names=pie_data.index, title='Spending by Category'))

                    st.subheader("Spending Trend (Area Chart)")
                    st.area_chart(data=spending_over_time, x='period', y='processed_amount')

                else:
                    st.warning("⚠️ The uploaded file does not have an 'account' column. Please upload a valid file!")
            else:
                st.warning("⚠️ Please upload your transactions file first!")
        else:
            st.info("⚠️ Please generate the dashboard from the Data tab first!")

    # --- Documentation Tab ---
    with tab4:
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