from src.data_loader import load_data
from src.metrics import calculate_metrics
from src.anomaly_detector import detect_anomalies
from src.business_summary import generate_ai_summary


def main():

    print("\n" + "=" * 70)
    print("🤖 AI BUSINESS ANALYST AGENT")
    print("=" * 70)

    # -------------------------------------------------
    # 1. LOAD DATA
    # -------------------------------------------------

    file_path = "data/sales_data.xlsx"

    print("\n📂 Loading business data...")

    df = load_data(file_path)

    # -------------------------------------------------
    # 2. CALCULATE BUSINESS METRICS
    # -------------------------------------------------

    print("\n📊 Calculating business metrics...")

    metrics = calculate_metrics(df)

    print("\nBUSINESS METRICS")
    print("-" * 50)

    for key, value in metrics.items():
        print(f"{key}: {value}")

    # -------------------------------------------------
    # 3. DETECT ANOMALIES
    # -------------------------------------------------

    print("\n🚨 Detecting business anomalies...")

    anomalies = detect_anomalies(df)

    if anomalies.empty:

        print("✅ No significant anomalies detected.")

    else:

        print(
            f"⚠️ {len(anomalies)} anomalous records detected!"
        )

        print("\n" + anomalies.to_string(index=False))

    # -------------------------------------------------
    # 4. GEMINI AI BUSINESS ANALYSIS
    # -------------------------------------------------

    print("\n🤖 Generating AI business analysis...")

    ai_summary = generate_ai_summary(
        metrics,
        anomalies.to_dict(orient="records")
    )

    # -------------------------------------------------
    # 5. FINAL REPORT
    # -------------------------------------------------

    print("\n")
    print("=" * 70)
    print("🤖 AI BUSINESS ANALYSIS")
    print("=" * 70)

    print(ai_summary)

    print("\n" + "=" * 70)
    print("✅ ANALYSIS COMPLETED SUCCESSFULLY")
    print("=" * 70)


if __name__ == "__main__":
    main()