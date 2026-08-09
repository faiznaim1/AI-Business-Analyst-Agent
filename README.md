# 🤖 AI Business Analyst Agent

> An AI-powered business analytics platform that transforms raw Excel and CSV data into interactive dashboards, business insights, anomaly detection, and AI-generated recommendations.

---

## 🚀 Live Demo

🌐 **Live Application:**  
https://ai-business-analyst-faiz.streamlit.app/

---

## 📌 Project Overview

**AI Business Analyst Agent** is a web-based data analytics application built with Python and Streamlit.

The application allows users to upload business data in **CSV, XLS, or XLSX** format and automatically performs data analysis.

Instead of manually analyzing spreadsheets, users can upload their business data and receive:

- 📊 Business KPIs
- 📈 Interactive trends
- 🌍 Regional performance analysis
- 🚨 Anomaly detection
- 🤖 AI-generated business insights
- 💡 Business recommendations

The project combines **Data Analytics + Visualization + Anomaly Detection + Generative AI** into a single application.

---

# 🎯 Project Objective

The main objective of this project is to build an intelligent business analytics assistant that can:

1. Process raw business data.
2. Calculate important business metrics.
3. Visualize business performance.
4. Detect unusual business activities.
5. Identify potential business problems.
6. Use AI to explain the data.
7. Generate actionable business recommendations.

---

# ✨ Key Features

## 📂 1. Business File Upload

Users can upload business datasets in:

- `.csv`
- `.xls`
- `.xlsx`

The application automatically reads and processes the uploaded file.

---

## 📊 2. Business KPI Dashboard

The dashboard calculates important business metrics such as:

- 💰 Total Revenue
- 🛒 Total Orders
- 👥 Total Customers
- 💵 Total Profit
- 📦 Average Order Value
- 📈 Revenue Growth

Example:

```text
Total Revenue       → ₹62,600,805.65
Total Orders        → 24,842
Total Customers     → 18,394
Total Profit        → ₹11,122,506.36
Average Order Value → ₹2,519.96
Revenue Growth      → -3.82%

                ┌─────────────────────┐
                │   Upload CSV/XLS/XLSX│
                └──────────┬──────────┘
                           ↓
                ┌─────────────────────┐
                │   Data Processing    │
                │      Pandas          │
                └──────────┬──────────┘
                           ↓
                ┌─────────────────────┐
                │ Business Metrics    │
                │ Revenue / Orders    │
                │ Profit / Customers  │
                └──────────┬──────────┘
                           ↓
                ┌─────────────────────┐
                │ Anomaly Detection   │
                └──────────┬──────────┘
                           ↓
                ┌─────────────────────┐
                │ Interactive Charts  │
                │      Plotly         │
                └──────────┬──────────┘
                           ↓
                ┌─────────────────────┐
                │    Google Gemini    │
                │     AI Analysis     │
                └──────────┬──────────┘
                           ↓
                ┌─────────────────────┐
                │ Business Insights   │
                │ & Recommendations   │
                └─────────────────────┘
