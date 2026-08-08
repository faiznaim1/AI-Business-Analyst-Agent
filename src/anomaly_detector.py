import pandas as pd
import numpy as np


def detect_anomalies(df):
    """
    Detect business metric anomalies using:
    1. Percentage change from regional baseline
    2. Robust statistical detection
    3. Business severity rules
    """

    data = df.copy()

    data["Date"] = pd.to_datetime(data["Date"])

    anomalies = []

    for region in data["Region"].unique():

        region_data = data[data["Region"] == region].copy()

        # Daily regional metrics
        daily = (
            region_data
            .groupby("Date")
            .agg({
                "Revenue": "sum",
                "Orders": "sum"
            })
            .reset_index()
            .sort_values("Date")
        )

        # -------------------------------------------------
        # Regional baselines
        # -------------------------------------------------

        revenue_baseline = daily["Revenue"].median()
        orders_baseline = daily["Orders"].median()

        # Percentage deviation from normal
        daily["Revenue_Change_%"] = (
            (daily["Revenue"] - revenue_baseline)
            / revenue_baseline
        ) * 100

        daily["Orders_Change_%"] = (
            (daily["Orders"] - orders_baseline)
            / orders_baseline
        ) * 100

        # -------------------------------------------------
        # Robust Z-score
        # -------------------------------------------------

        revenue_median = daily["Revenue"].median()
        orders_median = daily["Orders"].median()

        revenue_mad = (
            daily["Revenue"] - revenue_median
        ).abs().median()

        orders_mad = (
            daily["Orders"] - orders_median
        ).abs().median()

        revenue_mad = max(revenue_mad, 1)
        orders_mad = max(orders_mad, 1)

        daily["Revenue_Z"] = (
            0.6745
            * (daily["Revenue"] - revenue_median)
            / revenue_mad
        )

        daily["Orders_Z"] = (
            0.6745
            * (daily["Orders"] - orders_median)
            / orders_mad
        )

        # -------------------------------------------------
        # Business anomaly rules
        # -------------------------------------------------

        for _, row in daily.iterrows():

            revenue_drop = row["Revenue_Change_%"] <= -30
            orders_drop = row["Orders_Change_%"] <= -30

            statistical_revenue = abs(row["Revenue_Z"]) > 3
            statistical_orders = abs(row["Orders_Z"]) > 3

            # Strong business anomaly
            if (
                (revenue_drop and orders_drop)
                or statistical_revenue
                or statistical_orders
            ):

                # Determine severity
                if revenue_drop and orders_drop:
                    severity = "HIGH"

                elif revenue_drop or orders_drop:
                    severity = "MEDIUM"

                else:
                    severity = "LOW"

                anomaly_metrics = []

                if revenue_drop or statistical_revenue:
                    anomaly_metrics.append("Revenue")

                if orders_drop or statistical_orders:
                    anomaly_metrics.append("Orders")

                anomalies.append({
                    "Date": row["Date"],
                    "Region": region,
                    "Revenue": round(row["Revenue"], 2),
                    "Orders": int(row["Orders"]),
                    "Revenue_Change_%": round(
                        row["Revenue_Change_%"], 2
                    ),
                    "Orders_Change_%": round(
                        row["Orders_Change_%"], 2
                    ),
                    "Anomaly_Metrics": ", ".join(
                        anomaly_metrics
                    ),
                    "Severity": severity
                })

    return pd.DataFrame(anomalies)


# -------------------------------------------------
# Test the detector
# -------------------------------------------------

if __name__ == "__main__":

    file_path = "data/sales_data.xlsx"

    df = pd.read_excel(file_path)

    anomalies = detect_anomalies(df)

    print("\n🚨 BUSINESS ANOMALY DETECTION")
    print("=" * 80)

    if anomalies.empty:

        print("✅ No significant anomalies detected.")

    else:

        print(
            f"⚠️ {len(anomalies)} anomalous records detected!\n"
        )

        print(
            anomalies.to_string(index=False)
        )