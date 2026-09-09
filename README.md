# Personal Finance Dashboard (+ AI Insights)

An interactive Streamlit dashboard for budgeting and financial management, built on top of transaction exports (e.g. from the Bluecoins app). Upload a CSV of transactions and get spending breakdowns, trends, and now AI-generated insights.

> Based on [vinzalfaro/personal-finance-dashboard](https://github.com/vinzalfaro/personal-finance-dashboard). I forked the original data-pipeline/dashboard concept and extended it with a new color theme and two AI-powered features described below.

## What I Added

- 🎨 **New dark theme** — custom Streamlit theme + CSS (green/blue accent palette, styled metric cards, gradient chart colors) instead of the default light UI
- 🤖 **AI Spending Summary** — generates a short natural-language digest of your spending (top category, share of total, budgeting tip) using Groq's LLaMA 3 API, with an automatic rule-based fallback if no API key is set
- 🚨 **Unusual Transaction Detector** — statistical (z-score) outlier detection that flags transactions that look abnormally large for their category
- 📊 Restyled charts (bar/line/pie/area) to use the new color palette and render via Plotly consistently

## Features

- Upload transaction CSVs and auto-clean the data
- Filter by account and by daily/weekly/monthly view
- Spending breakdown by category (bar + pie charts)
- Spending trend over time (line + area charts)
- AI-generated spending summary and anomaly flagging
- Docker support for easy setup

## Tech Stack

Python · Pandas · SQLAlchemy · Plotly · Streamlit · Groq API (LLaMA 3) · PostgreSQL · Docker

## Project Snapshots

![Data](images/data_tab.png)
![Dashboard](images/dashboard_tab1.png)
![Dashboard](images/dashboard_tab2.png)

## Getting Started

1. Clone the repo
   ```bash
   git clone https://github.com/SalmanKhan123-dev/Personal-Finance-Dashboard.git
   cd Personal-Finance-Dashboard
   ```

2. Install dependencies
   ```bash
   pip install -r scripts/requirements.txt
   ```

3. (Optional) Set your Groq API key for AI-generated summaries — without it, the app falls back to a rule-based summary automatically:
   ```bash
   export GROQ_API_KEY=your_groq_api_key
   ```

4. Run the app
   ```bash
   cd scripts
   streamlit run app.py
   ```

5. Open your browser to `localhost:8501`

### Or with Docker

```bash
docker-compose build
docker-compose up
```

## How to Use

1. Export your transactions as CSV (or use any CSV with the same columns)
2. Go to the **Data** tab and upload the file
3. Click **Generate Dashboard**
4. Explore the **Dashboard** tab for charts, and the **AI Insights** tab for the AI summary and anomaly flags

## Credits

Original concept, data pipeline, and base dashboard by [vinzalfaro](https://github.com/vinzalfaro). AI Insights features, dark theme, and chart restyling by [Salman Khan (Sallu)](https://github.com/SalmanKhan123-dev).

## License

MIT