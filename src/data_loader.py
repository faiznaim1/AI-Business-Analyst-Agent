import pandas as pd


def load_data(file_path):
    """
    Load sales data from an Excel file.
    """

    df = pd.read_excel(file_path)

    print("✅ Excel file loaded successfully!")
    print(f"📊 Rows: {len(df)}")
    print(f"📋 Columns: {list(df.columns)}")

    return df


if __name__ == "__main__":

    file_path = "data/sales_data.xlsx"

    df = load_data(file_path)

    print("\n📌 First 5 rows:")
    print(df.head())