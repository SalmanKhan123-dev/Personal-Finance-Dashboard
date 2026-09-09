"""
AI Insights module for the Personal Finance Dashboard.

Adds two AI-powered features:
1. generate_ai_summary()  - a natural-language spending summary
   (uses Groq/LLaMA 3 if GROQ_API_KEY is set, otherwise falls back
   to a rule-based summary so the app still works with zero setup).
2. detect_anomalies()     - flags unusually large transactions per
   category using a z-score based outlier check.
"""

import os
import pandas as pd

try:
    from groq import Groq
    _GROQ_AVAILABLE = True
except ImportError:
    _GROQ_AVAILABLE = False


def _rule_based_summary(df: pd.DataFrame) -> str:
    """Fallback summary generator - no API key required."""
    if df.empty:
        return "No transaction data available to summarize."

    total_spent = df['processed_amount'].sum()
    avg_transaction = df['processed_amount'].mean()

    lines = [f"You made **{len(df)}** transactions totaling **{total_spent:,.2f}**."]

    if 'category' in df.columns:
        by_cat = df.groupby('category')['processed_amount'].sum()
        top_category = by_cat.idxmax()
        top_amt = by_cat.max()
        share = (top_amt / total_spent * 100) if total_spent else 0
        lines.append(
            f"Your top spending category is **{top_category}**, at **{top_amt:,.2f}** ({share:.1f}% of total)."
        )

    lines.append(f"Average transaction size: **{avg_transaction:,.2f}**.")
    return "\n\n".join(lines)


def generate_ai_summary(df: pd.DataFrame) -> str:
    """
    Returns a short natural-language summary of the spending data.
    Uses Groq (LLaMA 3) when GROQ_API_KEY is available; otherwise
    falls back to a deterministic rule-based summary.
    """
    api_key = os.environ.get("GROQ_API_KEY")

    if not (api_key and _GROQ_AVAILABLE) or df.empty:
        return _rule_based_summary(df)

    try:
        client = Groq(api_key=api_key)

        category_totals = (
            df.groupby('category')['processed_amount'].sum()
            .sort_values(ascending=False)
            .head(8)
            .round(2)
            .to_dict()
        )

        prompt = f"""
        You are a personal finance assistant. Given this spending breakdown
        by category, write a short, friendly 2-4 sentence summary:
        highlight the biggest spending area, give one actionable budgeting
        tip, and end on an encouraging note. Keep it concise, no headers.

        Spending by category: {category_totals}
        Total transactions: {len(df)}
        """

        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=250,
            temperature=0.6,
        )
        return response.choices[0].message.content.strip()

    except Exception:
        # API key invalid, rate limited, offline, etc. - fail safe.
        return _rule_based_summary(df)


def detect_anomalies(df: pd.DataFrame, z_threshold: float = 2.5) -> pd.DataFrame:
    """
    Flags unusually large transactions per category using a z-score
    on the absolute transaction amount within each category.
    Returns a DataFrame of flagged rows with a 'z_score' column,
    sorted by how extreme they are.
    """
    if df.empty or 'category' not in df.columns:
        return pd.DataFrame()

    working = df.copy()
    working['abs_amount'] = working['processed_amount'].abs()

    def _zscore(group):
        std = group['abs_amount'].std()
        mean = group['abs_amount'].mean()
        group['z_score'] = 0 if (std == 0 or pd.isna(std)) else (group['abs_amount'] - mean) / std
        return group

    scored = working.groupby('category', group_keys=False).apply(_zscore)
    flagged = scored[scored['z_score'].abs() >= z_threshold]
    return flagged.sort_values('z_score', ascending=False)