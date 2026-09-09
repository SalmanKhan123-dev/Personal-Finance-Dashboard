"""
AI Insights module for the Personal Finance Dashboard.

1. generate_ai_summary()  - a plain-English spending summary
   (uses Groq/LLaMA 3 if GROQ_API_KEY is set, otherwise falls back
   to a rule-based summary so the app still works with zero setup).
2. detect_anomalies()     - flags unusually large expenses using a
   z-score based outlier check across all expenses, plus a friendly
   one-line explanation of what was found.
"""

import os
import pandas as pd

try:
    from groq import Groq
    _GROQ_AVAILABLE = True
except ImportError:
    _GROQ_AVAILABLE = False


def _currency_symbol(df: pd.DataFrame) -> str:
    if 'currency' in df.columns and not df['currency'].dropna().empty:
        code = str(df['currency'].dropna().iloc[0]).upper()
        return {"USD": "$", "EUR": "€", "GBP": "£", "INR": "₹", "PHP": "₱"}.get(code, code + " ")
    return "$"


def _split_income_expense(df: pd.DataFrame):
    expenses = df[df['processed_amount'] < 0].copy()
    expenses['abs_amount'] = expenses['processed_amount'].abs()
    income = df[df['processed_amount'] > 0].copy()
    return expenses, income


def _rule_based_summary(df: pd.DataFrame) -> str:
    """Fallback summary generator - plain English, no API key required."""
    if df.empty:
        return "No transactions yet — upload a file to see your summary here."

    sym = _currency_symbol(df)
    expenses, income = _split_income_expense(df)

    if expenses.empty:
        return "No spending found in this file — just income, it looks like."

    total_spent = expenses['abs_amount'].sum()
    avg_expense = expenses['abs_amount'].mean()

    sentences = [
        f"You spent {sym}{total_spent:,.0f} in total across {len(expenses)} purchases."
    ]

    if 'category' in expenses.columns:
        by_cat = expenses.groupby('category')['abs_amount'].sum()
        top_category = by_cat.idxmax()
        top_amt = by_cat.max()
        share = (top_amt / total_spent * 100) if total_spent else 0
        sentences.append(
            f"Most of that went on **{top_category}** — {sym}{top_amt:,.0f}, or about {share:.0f}% of everything you spent."
        )

    sentences.append(f"On average, each purchase came out to around {sym}{avg_expense:,.0f}.")

    if not income.empty:
        total_income = income['processed_amount'].sum()
        net = total_income - total_spent
        if net >= 0:
            sentences.append(f"You brought in {sym}{total_income:,.0f}, so you came out {sym}{net:,.0f} ahead this period. 👍")
        else:
            sentences.append(f"You brought in {sym}{total_income:,.0f}, which means you spent {sym}{abs(net):,.0f} more than you earned this period.")

    return " ".join(sentences)


def generate_ai_summary(df: pd.DataFrame) -> str:
    """
    Returns a short, plain-English summary of the spending data.
    Uses Groq (LLaMA 3) when GROQ_API_KEY is available; otherwise
    falls back to a deterministic rule-based summary.
    """
    api_key = os.environ.get("GROQ_API_KEY")

    if not (api_key and _GROQ_AVAILABLE) or df.empty:
        return _rule_based_summary(df)

    try:
        expenses, income = _split_income_expense(df)
        if expenses.empty:
            return _rule_based_summary(df)

        client = Groq(api_key=api_key)
        sym = _currency_symbol(df)

        category_totals = (
            expenses.groupby('category')['abs_amount'].sum()
            .sort_values(ascending=False)
            .head(8)
            .round(2)
            .to_dict()
        )
        total_income = income['processed_amount'].sum() if not income.empty else 0

        prompt = f"""
        You are explaining someone's spending to them in plain, everyday
        language - imagine talking to a friend who isn't into finance
        jargon. No bullet points, no bold markdown, no percentages over
        100%, no technical terms like "z-score" or "variance". Just 2-4
        short, warm, easy-to-read sentences: mention the biggest spending
        category, give one simple money tip, and end on an encouraging
        note. Use the currency symbol "{sym}" for amounts.

        Expenses by category: {category_totals}
        Total income for period: {total_income:,.2f}
        Number of expense transactions: {len(expenses)}
        """

        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=220,
            temperature=0.6,
        )
        return response.choices[0].message.content.strip()

    except Exception:
        return _rule_based_summary(df)


def detect_anomalies(df: pd.DataFrame, z_threshold: float = 1.75) -> pd.DataFrame:
    """
    Flags unusually large expenses using a z-score computed across ALL
    expenses (not per-category), since per-category groups are often
    too small to be statistically reliable.
    """
    if df.empty:
        return pd.DataFrame()

    expenses, _ = _split_income_expense(df)
    if expenses.empty or len(expenses) < 4:
        return pd.DataFrame()

    mean = expenses['abs_amount'].mean()
    std = expenses['abs_amount'].std()
    if std == 0 or pd.isna(std):
        return pd.DataFrame()

    expenses['z_score'] = (expenses['abs_amount'] - mean) / std
    flagged = expenses[expenses['z_score'] >= z_threshold]
    return flagged.sort_values('z_score', ascending=False)


def describe_anomalies(anomalies: pd.DataFrame, df: pd.DataFrame) -> str:
    """One friendly sentence summarizing what the anomaly table found."""
    if anomalies.empty:
        return "Nothing unusual — your spending looks pretty consistent this period."

    sym = _currency_symbol(df)
    top = anomalies.iloc[0]
    label_col = next((c for c in ['title', 'item', 'description'] if c in anomalies.columns), None)
    label = f" ({top[label_col]})" if label_col else ""
    amount = abs(top['processed_amount'])

    if len(anomalies) == 1:
        return f"One purchase stands out{label} — {sym}{amount:,.0f}, well above what you usually spend."
    return f"{len(anomalies)} purchases stand out as unusually large, the biggest being{label} at {sym}{amount:,.0f}."