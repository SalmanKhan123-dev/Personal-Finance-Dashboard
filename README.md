````markdown
# 💰 Personal Finance Dashboard + AI Insights

An interactive **Personal Finance Dashboard** built with Streamlit that helps users understand, analyze, and manage their personal finances.

Upload your transaction data as a CSV file and get interactive spending breakdowns, financial trends, category-wise analysis, unusual transaction detection, and AI-powered financial insights — all through a modern dashboard.

---

## ✨ Features

### 📂 Transaction Data Upload

- Upload transaction data through a CSV file
- Automatically clean and process the uploaded data
- Supports transaction-based financial analysis
- Easy-to-use Data tab for importing financial records

### 📊 Interactive Financial Dashboard

Get a clear overview of your financial activity through interactive visualizations.

- Daily, weekly, and monthly analysis
- Account-wise filtering
- Category-wise spending analysis
- Income and expenditure tracking
- Interactive financial metrics
- Trend analysis over time

### 📈 Spending Visualization

The dashboard provides multiple interactive Plotly visualizations:

- 📊 Bar charts for category-wise spending
- 🥧 Pie charts for spending distribution
- 📈 Line charts for spending trends
- 🌊 Area charts for financial activity over time

### 🤖 AI Spending Summary

The application uses **Groq's LLaMA 3 API** to generate a natural-language summary of your financial activity.

The AI insight can highlight:

- Top spending category
- Percentage of total spending
- Major spending patterns
- Overall spending behavior
- Personalized budgeting suggestions

If a Groq API key is not configured, the application automatically uses a **rule-based fallback** to generate useful spending insights.

### 🚨 Unusual Transaction Detector

The dashboard includes a statistical anomaly detection system based on **z-score analysis**.

It identifies transactions that appear unusually large compared with typical transactions within their category.

This can help users:

- Identify unexpected expenses
- Detect unusually high transactions
- Review potentially incorrect entries
- Understand abnormal spending patterns

### 🎨 Modern Dark UI

The dashboard uses a customized dark interface with:

- Green and blue accent colors
- Styled metric cards
- Gradient chart colors
- Consistent Plotly visualizations
- Clean and responsive dashboard layout

### 🐳 Docker Support

The project includes Docker support for easier deployment and environment setup.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| 🐍 **Python** | Core programming language |
| 🐼 **Pandas** | Data processing and analysis |
| 🗄️ **PostgreSQL** | Database management |
| 🔗 **SQLAlchemy** | Database connectivity |
| 📊 **Plotly** | Interactive data visualization |
| 🎈 **Streamlit** | Dashboard and web application |
| 🤖 **Groq API** | AI-powered financial insights |
| 🧠 **LLaMA 3** | Natural-language AI analysis |
| 🐳 **Docker** | Containerization and deployment |

---

## 🏗️ Project Structure

```text
Personal-Finance-Dashboard/
│
├── images/
│   ├── data_tab.png
│   ├── dashboard_tab1.png
│   └── dashboard_tab2.png
│
├── scripts/
│   ├── app.py
│   ├── requirements.txt
│   └── ...
│
├── .gitignore
├── README.md
└── docker-compose.yml
````

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/SalmanKhan123-dev/Personal-Finance-Dashboard.git
```

```bash
cd Personal-Finance-Dashboard
```

### 2. Install Dependencies

```bash
pip install -r scripts/requirements.txt
```

### 3. Configure Groq API

AI-generated financial summaries are optional.

If you want to enable AI-powered insights, set your Groq API key.

#### Windows PowerShell

```powershell
$env:GROQ_API_KEY="your_groq_api_key"
```

#### Linux / macOS

```bash
export GROQ_API_KEY=your_groq_api_key
```

If no API key is provided, the application automatically uses its rule-based fallback.

### 4. Run the Application

```bash
cd scripts
streamlit run app.py
```

### 5. Open the Dashboard

After starting Streamlit, open:

```text
http://localhost:8501
```

---

## 🐳 Running with Docker

You can also run the project using Docker.

### Build the container

```bash
docker-compose build
```

### Start the application

```bash
docker-compose up
```

The application will then be available through the configured Streamlit port.

---

## 📖 How to Use

### Step 1 — Prepare Your Data

Export your financial transactions as a CSV file.

Your CSV should contain the required transaction information used by the dashboard.

### Step 2 — Upload Data

Open the application and navigate to the:

**Data → Upload CSV**

section.

### Step 3 — Generate Dashboard

Upload your transaction file and click:

**Generate Dashboard**

### Step 4 — Analyze Your Finances

Navigate to the **Dashboard** tab to explore:

* Spending categories
* Income and expenditure
* Account-wise data
* Daily trends
* Weekly trends
* Monthly trends

### Step 5 — Explore AI Insights

Open the **AI Insights** tab to view:

* 🤖 AI-generated spending summary
* 💡 Budgeting suggestions
* 🚨 Unusual transaction alerts
* 📊 Spending patterns

---

## 🤖 AI Insights Workflow

```text
Transaction CSV
       ↓
Data Cleaning
       ↓
Transaction Processing
       ↓
Financial Analysis
       ↓
 ┌───────────────┬──────────────────┐
 ↓               ↓                  ↓
Spending       Trend Analysis    Anomaly Detection
Analysis                          (Z-Score)
 ↓               ↓                  ↓
 └───────────────┴──────────────────┘
                 ↓
          AI Insight Generation
                 ↓
        Financial Recommendations
```

---

## 🚨 Anomaly Detection

The unusual transaction detector uses **statistical z-score analysis** to identify transactions that significantly differ from the normal spending behavior of their category.

A simplified z-score can be represented as:

```text
z = (x - μ) / σ
```

Where:

* `x` = transaction amount
* `μ` = mean transaction amount
* `σ` = standard deviation

Transactions with unusually high deviations can be flagged for further review.

---

## 🎨 Dashboard Screenshots

### 📂 Data Tab

![Data Tab](images/data_tab.png)

### 📊 Dashboard — Overview

![Dashboard](images/dashboard_tab1.png)

### 📈 Dashboard — Analysis

![Dashboard](images/dashboard_tab2.png)

---

## 🔐 Privacy & Security

Financial data can contain sensitive information.

For safer usage:

* Do not upload confidential banking credentials
* Do not store API keys directly in source code
* Use environment variables for API keys
* Avoid committing `.env` files to GitHub
* Use anonymized transaction data when sharing the project publicly

---

## 🔮 Future Enhancements

Potential future improvements include:

* 📱 Mobile-friendly dashboard
* 💳 Credit card and bank account integration
* 🎯 Personalized monthly budgets
* 📅 Automated monthly financial reports
* 🔮 Expense forecasting
* 📊 Advanced predictive analytics
* 🤖 More personalized AI financial recommendations
* 📧 Automated financial report notifications
* 🔔 Budget limit alerts
* 👤 Multi-user support

---

## 📌 Project Highlights

* Built an interactive personal finance analytics platform
* Implemented automated transaction data processing
* Created interactive financial visualizations using Plotly
* Added AI-powered natural-language financial insights
* Implemented statistical anomaly detection using z-scores
* Added rule-based fallback for AI functionality
* Designed a custom dark-themed dashboard
* Added Docker support for deployment and portability

---

## 📄 License

This project is licensed under the **MIT License**.

---

## ⭐ Support

If you find this project useful, consider giving the repository a ⭐ on GitHub.

**Built with Python, Streamlit, Pandas, Plotly, PostgreSQL, and AI.**

```

