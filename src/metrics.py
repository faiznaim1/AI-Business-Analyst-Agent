import pandas as pd


def calculate_metrics(df):

    total_revenue = df["Revenue"].sum()
    total_orders = df["Orders"].sum()
    total_customers = df["Customers"].sum()
    total_profit = df["Profit"].sum()

    average_order_value = total_revenue / total_orders

    # Daily revenue
    daily_revenue = (
        df.groupby("Date")["Revenue"]
        .sum()
        .sort_index()
    )

    # Compare first half vs second half
    midpoint = len(daily_revenue) // 2

    first_period_revenue = daily_revenue.iloc[:midpoint].sum()
    second_period_revenue = daily_revenue.iloc[midpoint:].sum()

    revenue_growth = (
        (second_period_revenue - first_period_revenue)
        / first_period_revenue
    ) * 100

    metrics = {
        "total_revenue": round(total_revenue, 2),
        "total_orders": int(total_orders),
        "total_customers": int(total_customers),
        "total_profit": round(total_profit, 2),
        "average_order_value": round(average_order_value, 2),
        "revenue_growth_percent": round(revenue_growth, 2)
    }

    return metrics


if __name__ == "__main__":

    file_path = "data/sales_data.xlsx"

    df = pd.read_excel(file_path)

    metrics = calculate_metrics(df)

    print("\n📊 BUSINESS METRICS")
    print("-" * 40)

    for key, value in metrics.items():
        print(f"{key}: {value}")