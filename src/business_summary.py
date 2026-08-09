import os
from dotenv import load_dotenv
import streamlit as st
from google import genai

load_dotenv()

try:

    api_key = st.secrets.get("GEMINI_API_KEY")

except Exception:

    api_key = os.getenv("GEMINI_API_KEY")

if not api_key:

    raise ValueError("GEMINI_API_KEY not found")

client = genai.Client(api_key=api_key)

def generate_ai_summary(metrics, anomalies):
    prompt = f"""
You are an AI Business Analyst.

Analyze the following business data.

BUSINESS METRICS:
{metrics}

ANOMALIES:
{anomalies}

Give a concise business analysis containing:

1. Overall Performance
2. Important Problems
3. Possible Reasons
4. Business Recommendations

Use simple professional language.
Focus on actionable insights.
"""

    response = client.models.generate_content(
        model="models/gemini-3.1-flash-lite-preview",
        contents=prompt
    )

    return response.text


if __name__ == "__main__":

    metrics = {
        "Total Revenue": 62600805.65,
        "Total Orders": 24842,
        "Total Customers": 18394,
        "Total Profit": 11122506.36,
        "Average Order Value": 2519.96,
        "Revenue Growth": -3.82
    }

    anomalies = [
        "North region has multiple high-severity revenue and order anomalies",
        "Revenue and orders dropped significantly on several dates"
    ]

    print("\n🤖 AI BUSINESS ANALYSIS")
    print("=" * 60)

    result = generate_ai_summary(metrics, anomalies)

    print(result)