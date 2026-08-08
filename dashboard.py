import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from io import BytesIO

from src.business_summary import generate_ai_summary


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Business Analyst",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# SESSION STATE
# ============================================================

if "uploaded_df" not in st.session_state:
    st.session_state.uploaded_df = None

if "analysis_ready" not in st.session_state:
    st.session_state.analysis_ready = False

if "selected_file_name" not in st.session_state:
    st.session_state.selected_file_name = None

if "analysis_error" not in st.session_state:
    st.session_state.analysis_error = None

if "ai_result" not in st.session_state:
    st.session_state.ai_result = None


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #0f172a;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4 {
        color: #ffffff !important;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 16px;
        margin-bottom: 10px;
    }

    .section-title {
        color: #ffffff;
        font-size: 22px;
        font-weight: 700;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    .metric-card {
        background: linear-gradient(
            145deg,
            #263f67,
            #172b48
        );
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #4774a8;
        min-height: 125px;
        box-shadow: 0 5px 18px rgba(0,0,0,0.20);
    }

    .metric-icon {
        font-size: 25px;
        margin-bottom: 5px;
    }

    .metric-title {
        color: #cbd5e1;
        font-size: 14px;
        margin-bottom: 5px;
    }

    .metric-value {
        color: #ffffff;
        font-size: 27px;
        font-weight: 700;
    }

    .info-box {
        background: #172b48;
        border: 1px solid #31557d;
        border-radius: 14px;
        padding: 24px;
        margin-top: 20px;
    }

    .ai-box {
        background: #172b48;
        border: 1px solid #4774a8;
        padding: 25px;
        border-radius: 16px;
        color: #e2e8f0;
        line-height: 1.7;
    }

    .file-name {
        color: #e2e8f0;
        font-size: 14px;
    }

    [data-testid="stSidebar"] {
        background-color: #202638;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def clean_column_name(column):
    """
    Clean column names so different Excel/CSV naming styles
    become easier to detect.
    """

    column = str(column).strip()

    column = (
        column
        .replace("\n", " ")
        .replace("-", "_")
        .replace("/", "_")
    )

    column = "_".join(column.split())

    return column


def find_column(df, possible_names):
    """
    Find a column using multiple possible names.
    """

    normalized = {}

    for col in df.columns:
        key = (
            str(col)
            .strip()
            .lower()
            .replace(" ", "")
            .replace("_", "")
            .replace("-", "")
        )

        normalized[key] = col

    for name in possible_names:

        key = (
            name
            .strip()
            .lower()
            .replace(" ", "")
            .replace("_", "")
            .replace("-", "")
        )

        if key in normalized:
            return normalized[key]

    # Partial matching
    for key, original in normalized.items():

        for name in possible_names:

            clean_name = (
                name
                .strip()
                .lower()
                .replace(" ", "")
                .replace("_", "")
                .replace("-", "")
            )

            if clean_name in key or key in clean_name:
                return original

    return None


def read_uploaded_file(uploaded_file):
    """
    Safely read CSV, XLSX and XLS files.
    """

    file_name = uploaded_file.name.lower()

    file_bytes = uploaded_file.getvalue()

    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    if file_name.endswith(".csv"):

        encodings = [
            "utf-8",
            "cp1252",
            "latin1"
        ]

        last_error = None

        for encoding in encodings:

            try:

                return pd.read_csv(
                    BytesIO(file_bytes),
                    encoding=encoding
                )

            except UnicodeDecodeError as error:

                last_error = error

        raise ValueError(
            f"Could not decode CSV file. "
            f"Please save the CSV as UTF-8 and try again.\n\n"
            f"Original error: {last_error}"
        )

    # --------------------------------------------------------
    # XLSX
    # --------------------------------------------------------

    if file_name.endswith(".xlsx"):

        return pd.read_excel(
            BytesIO(file_bytes),
            engine="openpyxl"
        )

    # --------------------------------------------------------
    # XLS
    # --------------------------------------------------------

    if file_name.endswith(".xls"):

        return pd.read_excel(
            BytesIO(file_bytes),
            engine="xlrd"
        )

    raise ValueError(
        "Unsupported file type. Please upload CSV, XLSX or XLS."
    )


def prepare_dataframe(df):
    """
    Prepare uploaded business data dynamically.
    """

    df = df.copy()

    # --------------------------------------------------------
    # Remove completely empty rows/columns
    # --------------------------------------------------------

    df = df.dropna(axis=0, how="all")
    df = df.dropna(axis=1, how="all")

    if df.empty:
        raise ValueError("The uploaded file is empty.")

    # --------------------------------------------------------
    # Clean column names
    # --------------------------------------------------------

    df.columns = [
        clean_column_name(col)
        for col in df.columns
    ]

    # --------------------------------------------------------
    # Detect important columns
    # --------------------------------------------------------

    date_col = find_column(
        df,
        [
            "Date",
            "Order Date",
            "Transaction Date",
            "Sales Date",
            "Invoice Date",
            "Created Date",
            "Timestamp"
        ]
    )

    revenue_col = find_column(
        df,
        [
            "Revenue",
            "Sales",
            "Sales Amount",
            "Revenue Amount",
            "Amount",
            "Total Sales",
            "Net Sales",
            "Total Revenue"
        ]
    )

    orders_col = find_column(
        df,
        [
            "Orders",
            "Order Count",
            "Order Quantity",
            "Number of Orders",
            "Quantity",
            "Units"
        ]
    )

    profit_col = find_column(
        df,
        [
            "Profit",
            "Net Profit",
            "Gross Profit",
            "Profit Amount"
        ]
    )

    region_col = find_column(
        df,
        [
            "Region",
            "Area",
            "Territory",
            "Zone",
            "Location"
        ]
    )

    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    if date_col is not None:

        converted_date = pd.to_datetime(
            df[date_col],
            errors="coerce"
        )

        if converted_date.notna().sum() > 0:

            df["Date"] = converted_date

        else:

            df["Date"] = pd.RangeIndex(
                start=0,
                stop=len(df)
            )

    else:

        # If there is no date column, create an index date
        df["Date"] = pd.RangeIndex(
            start=0,
            stop=len(df)
        )

    # --------------------------------------------------------
    # REVENUE
    # --------------------------------------------------------

    if revenue_col is not None:

        df["Revenue"] = pd.to_numeric(
            df[revenue_col],
            errors="coerce"
        )

    else:

        # Try to find a suitable numeric column
        numeric_candidates = []

        for col in df.columns:

            if col == "Date":
                continue

            numeric = pd.to_numeric(
                df[col],
                errors="coerce"
            )

            if numeric.notna().sum() > 0:
                numeric_candidates.append(
                    (col, numeric.notna().sum())
                )

        if numeric_candidates:

            best_col = max(
                numeric_candidates,
                key=lambda x: x[1]
            )[0]

            df["Revenue"] = pd.to_numeric(
                df[best_col],
                errors="coerce"
            )

        else:

            df["Revenue"] = 0.0

    # --------------------------------------------------------
    # ORDERS
    # --------------------------------------------------------

    if orders_col is not None:

        df["Orders"] = pd.to_numeric(
            df[orders_col],
            errors="coerce"
        ).fillna(0)

    else:

        # Each row is treated as one transaction/order
        df["Orders"] = 1

    # --------------------------------------------------------
    # PROFIT
    # --------------------------------------------------------

    if profit_col is not None:

        df["Profit"] = pd.to_numeric(
            df[profit_col],
            errors="coerce"
        )

    else:

        # Profit unavailable
        df["Profit"] = np.nan

    # --------------------------------------------------------
    # REGION
    # --------------------------------------------------------

    if region_col is not None:

        df["Region"] = (
            df[region_col]
            .astype(str)
            .replace("nan", "Unknown")
        )

    else:

        df["Region"] = "All"

    # --------------------------------------------------------
    # Remove invalid revenue rows
    # --------------------------------------------------------

    df = df.dropna(
        subset=["Revenue"]
    ).reset_index(drop=True)

    if df.empty:
        raise ValueError(
            "No usable numeric business data was found."
        )

    return df


def calculate_dynamic_metrics(df):
    """
    Calculate dashboard KPIs.
    """

    total_revenue = float(
        df["Revenue"].sum()
    )

    total_orders = float(
        df["Orders"].sum()
    )

    if df["Profit"].notna().any():

        total_profit = float(
            df["Profit"].fillna(0).sum()
        )

    else:

        total_profit = None

    if total_orders > 0:

        average_order_value = (
            total_revenue / total_orders
        )

    else:

        average_order_value = 0

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "total_profit": total_profit,
        "average_order_value": average_order_value
    }


def detect_dynamic_anomalies(df):
    """
    Detect unusual Revenue/Orders records using
    IQR-based detection.
    """

    result = df.copy()

    anomaly_columns = []

    # --------------------------------------------------------
    # Revenue anomaly
    # --------------------------------------------------------

    if result["Revenue"].nunique() > 3:

        q1 = result["Revenue"].quantile(0.25)
        q3 = result["Revenue"].quantile(0.75)

        iqr = q3 - q1

        if iqr > 0:

            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr

            revenue_anomaly = (
                (result["Revenue"] < lower) |
                (result["Revenue"] > upper)
            )

        else:

            revenue_anomaly = pd.Series(
                False,
                index=result.index
            )

    else:

        revenue_anomaly = pd.Series(
            False,
            index=result.index
        )

    # --------------------------------------------------------
    # Orders anomaly
    # --------------------------------------------------------

    if result["Orders"].nunique() > 3:

        q1 = result["Orders"].quantile(0.25)
        q3 = result["Orders"].quantile(0.75)

        iqr = q3 - q1

        if iqr > 0:

            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr

            orders_anomaly = (
                (result["Orders"] < lower) |
                (result["Orders"] > upper)
            )

        else:

            orders_anomaly = pd.Series(
                False,
                index=result.index
            )

    else:

        orders_anomaly = pd.Series(
            False,
            index=result.index
        )

    # --------------------------------------------------------
    # Create anomaly labels
    # --------------------------------------------------------

    result["Anomaly_Metrics"] = ""

    result.loc[
        revenue_anomaly,
        "Anomaly_Metrics"
    ] = "Revenue"

    result.loc[
        orders_anomaly,
        "Anomaly_Metrics"
    ] = result.loc[
        orders_anomaly,
        "Anomaly_Metrics"
    ].apply(
        lambda x: (
            "Orders"
            if x == ""
            else x + ", Orders"
        )
    )

    anomalies = result[
        result["Anomaly_Metrics"] != ""
    ].copy()

    if anomalies.empty:

        return anomalies

    # --------------------------------------------------------
    # Severity
    # --------------------------------------------------------

    anomalies["Severity"] = "MEDIUM"

    both = (
        anomalies["Anomaly_Metrics"]
        .str.contains("Revenue") &
        anomalies["Anomaly_Metrics"]
        .str.contains("Orders")
    )

    anomalies.loc[
        both,
        "Severity"
    ] = "HIGH"

    return anomalies


def format_number(value):
    """
    Format numbers for UI.
    """

    if value is None:
        return "N/A"

    if pd.isna(value):
        return "N/A"

    return f"{value:,.0f}"


def make_ai_summary(metrics, anomalies):
    """
    Safely call existing AI summary function.
    """

    try:

        return generate_ai_summary(
            metrics,
            anomalies
        )

    except Exception as error:

        return (
            "### AI Analysis\n\n"
            f"AI summary could not be generated right now.\n\n"
            f"Error: `{error}`\n\n"
            "The uploaded data was successfully analyzed "
            "locally."
        )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🤖 AI Analyst")

    st.markdown(
        "<p style='color:#94a3b8;'>"
        "Intelligent Business Insights"
        "</p>",
        unsafe_allow_html=True
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "📊 Dashboard",
            "📈 Trends",
            "🚨 Anomalies",
            "🤖 AI Analysis"
        ]
    )

    st.divider()

    st.markdown("### 📂 Data")

    st.markdown(
        "**Upload business file**"
    )

    uploaded_file = st.file_uploader(
        "Upload",
        type=["xlsx", "xls", "csv"],
        label_visibility="collapsed"
    )

    # --------------------------------------------------------
    # FILE SELECTED
    # --------------------------------------------------------

    if uploaded_file is not None:

        st.caption(
            f"Selected: **{uploaded_file.name}**"
        )

        # ----------------------------------------------------
        # SEND & ANALYZE BUTTON
        # ----------------------------------------------------

        if st.button(
            "🚀 Send & Analyze",
            use_container_width=True,
            type="primary"
        ):

            with st.spinner(
                "Analyzing your business file..."
            ):

                try:

                    raw_df = read_uploaded_file(
                        uploaded_file
                    )

                    prepared_df = prepare_dataframe(
                        raw_df
                    )

                    st.session_state.uploaded_df = (
                        prepared_df
                    )

                    st.session_state.analysis_ready = True

                    st.session_state.selected_file_name = (
                        uploaded_file.name
                    )

                    st.session_state.analysis_error = None

                    st.session_state.ai_result = None

                    st.rerun()

                except Exception as error:

                    st.session_state.analysis_ready = False

                    st.session_state.analysis_error = str(
                        error
                    )

        # ----------------------------------------------------
        # ERROR
        # ----------------------------------------------------

        if st.session_state.analysis_error:

            st.error(
                "Unable to analyze file:\n\n"
                + st.session_state.analysis_error
            )

    else:

        st.caption(
            "CSV, XLSX and XLS supported"
        )

    st.divider()

    st.caption(
        "AI Business Analyst Agent"
    )

    st.caption(
        "Powered by Gemini"
    )


# ============================================================
# WELCOME SCREEN
# ============================================================

if not st.session_state.analysis_ready:

    st.markdown(
        "# 🤖 AI Business Analyst"
    )

    st.markdown(
        "<p class='subtitle'>"
        "Upload your business data and generate "
        "actionable AI-powered insights."
        "</p>",
        unsafe_allow_html=True
    )

    st.divider()

    st.info(
        "👈 Select an Excel/CSV file from the sidebar "
        "and click **🚀 Send & Analyze**."
    )

    st.markdown(
        """
        <div class="info-box">

        <h2>💡 How it works</h2>

        <p>
        <b>1.</b> Upload your structured business dataset.
        </p>

        <p>
        <b>2.</b> Click <b>🚀 Send & Analyze</b>.
        </p>

        <p>
        <b>3.</b> Explore dynamically generated metrics,
        trends and anomalies.
        </p>

        <p>
        <b>4.</b> Generate AI-powered business insights.
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.stop()


# ============================================================
# GET ANALYZED DATA
# ============================================================

df = st.session_state.uploaded_df.copy()


# ============================================================
# CALCULATIONS
# ============================================================

metrics = calculate_dynamic_metrics(df)

anomalies = detect_dynamic_anomalies(df)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    "# 🤖 AI Business Analyst"
)

st.markdown(
    "<p class='subtitle'>"
    "Transform your business data into actionable "
    "AI-powered insights."
    "</p>",
    unsafe_allow_html=True
)

st.caption(
    f"📄 Analyzed file: "
    f"**{st.session_state.selected_file_name}**"
)

st.divider()


# ============================================================
# DASHBOARD
# ============================================================

if page == "📊 Dashboard":

    st.markdown(
        "<div class='section-title'>"
        "📊 Business Overview"
        "</div>",
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2, col3, col4 = st.columns(4)

    # --------------------------------------------------------
    # REVENUE
    # --------------------------------------------------------

    with col1:

        st.markdown(
            f"""
            <div class="metric-card">

            <div class="metric-icon">💰</div>

            <div class="metric-title">
            Total Revenue
            </div>

            <div class="metric-value">
            ₹{format_number(metrics["total_revenue"])}
            </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # ORDERS
    # --------------------------------------------------------

    with col2:

        st.markdown(
            f"""
            <div class="metric-card">

            <div class="metric-icon">🛒</div>

            <div class="metric-title">
            Total Orders
            </div>

            <div class="metric-value">
            {format_number(metrics["total_orders"])}
            </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # PROFIT
    # --------------------------------------------------------

    with col3:

        st.markdown(
            f"""
            <div class="metric-card">

            <div class="metric-icon">💎</div>

            <div class="metric-title">
            Total Profit
            </div>

            <div class="metric-value">
            {"₹" + format_number(metrics["total_profit"])
             if metrics["total_profit"] is not None
             else "N/A"}
            </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # AOV
    # --------------------------------------------------------

    with col4:

        st.markdown(
            f"""
            <div class="metric-card">

            <div class="metric-icon">📦</div>

            <div class="metric-title">
            Average Order Value
            </div>

            <div class="metric-value">
            ₹{format_number(metrics["average_order_value"])}
            </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    # ========================================================
    # REVENUE TREND
    # ========================================================

    st.markdown(
        "<div class='section-title'>"
        "📈 Revenue Trend"
        "</div>",
        unsafe_allow_html=True
    )

    if pd.api.types.is_datetime64_any_dtype(
        df["Date"]
    ):

        daily_revenue = (
            df.groupby("Date")["Revenue"]
            .sum()
            .reset_index()
        )

        fig = px.line(
            daily_revenue,
            x="Date",
            y="Revenue",
            markers=True,
            title="Daily Revenue"
        )

    else:

        chart_df = df.reset_index()

        fig = px.line(
            chart_df,
            x="index",
            y="Revenue",
            markers=True,
            title="Revenue Trend"
        )

    fig.update_layout(
        template="plotly_dark",
        height=430,
        paper_bgcolor="#172b48",
        plot_bgcolor="#172b48",
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ========================================================
    # REGION
    # ========================================================

    if (
        "Region" in df.columns and
        df["Region"].nunique() > 1
    ):

        st.markdown(
            "<div class='section-title'>"
            "🌎 Regional Performance"
            "</div>",
            unsafe_allow_html=True
        )

        regional = (
            df.groupby("Region")["Revenue"]
            .sum()
            .reset_index()
            .sort_values(
                "Revenue",
                ascending=False
            )
        )

        fig_region = px.bar(
            regional,
            x="Region",
            y="Revenue",
            title="Revenue by Region"
        )

        fig_region.update_layout(
            template="plotly_dark",
            height=400,
            paper_bgcolor="#172b48",
            plot_bgcolor="#172b48"
        )

        st.plotly_chart(
            fig_region,
            use_container_width=True
        )

    # ========================================================
    # ANOMALY SUMMARY
    # ========================================================

    st.markdown(
        "<div class='section-title'>"
        "🚨 Anomaly Detection"
        "</div>",
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Anomalies Detected",
            len(anomalies)
        )

    with col2:

        if not anomalies.empty:

            high_count = len(
                anomalies[
                    anomalies["Severity"] == "HIGH"
                ]
            )

        else:

            high_count = 0

        st.metric(
            "High Severity",
            high_count
        )


# ============================================================
# TRENDS
# ============================================================

elif page == "📈 Trends":

    st.markdown(
        "# 📈 Business Trends"
    )

    metric = st.selectbox(
        "Select Metric",
        [
            "Revenue",
            "Orders",
            "Profit"
        ]
    )

    # If Profit is unavailable
    if (
        metric == "Profit" and
        df["Profit"].isna().all()
    ):

        st.info(
            "Profit data is not available in this file."
        )

    else:

        if pd.api.types.is_datetime64_any_dtype(
            df["Date"]
        ):

            daily = (
                df.groupby("Date")[metric]
                .sum()
                .reset_index()
            )

            fig = px.line(
                daily,
                x="Date",
                y=metric,
                markers=True,
                title=f"{metric} Trend"
            )

        else:

            chart_df = df.reset_index()

            fig = px.line(
                chart_df,
                x="index",
                y=metric,
                markers=True,
                title=f"{metric} Trend"
            )

        fig.update_layout(
            template="plotly_dark",
            height=500,
            paper_bgcolor="#172b48",
            plot_bgcolor="#172b48"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ============================================================
# ANOMALIES
# ============================================================

elif page == "🚨 Anomalies":

    st.markdown(
        "# 🚨 Business Anomalies"
    )

    if anomalies.empty:

        st.success(
            "No significant anomalies detected."
        )

    else:

        st.warning(
            f"{len(anomalies)} anomalous "
            "records detected."
        )

        display_columns = [
            col
            for col in [
                "Date",
                "Region",
                "Revenue",
                "Orders",
                "Profit",
                "Anomaly_Metrics",
                "Severity"
            ]
            if col in anomalies.columns
        ]

        st.dataframe(
            anomalies[display_columns],
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# AI ANALYSIS
# ============================================================

elif page == "🤖 AI Analysis":

    st.markdown(
        "# 🤖 AI Business Analysis"
    )

    st.markdown(
        "Generate AI-powered business insights using "
        "your uploaded data."
    )

    st.divider()

    if st.button(
        "🚀 Generate AI Analysis",
        use_container_width=True,
        type="primary"
    ):

        with st.spinner(
            "🤖 AI is analyzing your business data..."
        ):

            ai_result = make_ai_summary(
                metrics,
                anomalies.to_dict("records")
            )

            st.session_state.ai_result = ai_result

    if st.session_state.ai_result:

        st.success(
            "Analysis completed successfully!"
        )

        st.markdown(
            f"""
            <div class="ai-box">
            {st.session_state.ai_result}
            </div>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    "<br><hr>"
    "<p style='text-align:center;color:#64748b;'>"
    "AI Business Analyst Agent • "
    "Data-driven insights for modern businesses"
    "</p>",
    unsafe_allow_html=True
)