import pandas as pd
import numpy as np

# Reproducible data
np.random.seed(42)

# 90 days
dates = pd.date_range(
    start="2026-01-01",
    periods=90,
    freq="D"
)

regions = ["North", "South", "East", "West"]
products = ["Laptop", "Mobile", "Tablet", "Headphones"]

data = []

for date in dates:
    for region in regions:

        orders = int(np.random.randint(40, 100))
        customers = int(np.random.randint(30, orders + 1))
        revenue = float(orders * np.random.randint(1500, 3500))
        profit = float(revenue * np.random.uniform(0.10, 0.25))

        data.append({
            "Date": date,
            "Region": region,
            "Product": np.random.choice(products),
            "Revenue": round(revenue, 2),
            "Orders": orders,
            "Customers": customers,
            "Profit": round(profit, 2)
        })

# Create DataFrame
df = pd.DataFrame(data)

# Make sure numeric columns have correct types
df["Revenue"] = df["Revenue"].astype(float)
df["Orders"] = df["Orders"].astype(int)
df["Customers"] = df["Customers"].astype(int)
df["Profit"] = df["Profit"].astype(float)

# -------------------------------------------------
# Create intentional business anomaly
# -------------------------------------------------

anomaly_rows = (
    (df["Date"] >= "2026-03-10") &
    (df["Date"] <= "2026-03-15") &
    (df["Region"] == "North")
)

# Modify rows one by one to avoid pandas dtype issue
for index in df.index[anomaly_rows]:

    old_revenue = float(df.at[index, "Revenue"])
    old_orders = int(df.at[index, "Orders"])

    new_revenue = round(old_revenue * 0.35, 2)
    new_orders = max(1, round(old_orders * 0.40))

    df.at[index, "Revenue"] = new_revenue
    df.at[index, "Orders"] = new_orders

    # Recalculate profit
    df.at[index, "Profit"] = round(
        new_revenue * np.random.uniform(0.10, 0.25),
        2
    )

# -------------------------------------------------
# Save Excel file
# -------------------------------------------------

output_path = "data/sales_data.xlsx"

df.to_excel(
    output_path,
    index=False
)

print("✅ Dataset created successfully!")
print(f"📁 Saved to: {output_path}")
print(f"📊 Rows: {len(df)}")
print(f"📋 Columns: {list(df.columns)}")
print("🚨 North region anomaly created successfully!")