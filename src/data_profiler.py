import pandas as pd


def profile_data(df):
    """
    Analyze uploaded business dataset and identify
    important column types automatically.
    """

    profile = {
        "rows": len(df),
        "columns": len(df.columns),
        "numeric_columns": [],
        "categorical_columns": [],
        "date_columns": [],
        "revenue_column": None,
        "profit_column": None,
        "cost_column": None,
        "orders_column": None,
        "quantity_column": None,
    }

    # ---------------------------------------------------------
    # Detect column types
    # ---------------------------------------------------------

    for column in df.columns:

        col = str(column).strip()
        lower = col.lower()

        # Numeric
        if pd.api.types.is_numeric_dtype(df[column]):
            profile["numeric_columns"].append(col)

        # Categorical
        elif pd.api.types.is_object_dtype(df[column]):
            profile["categorical_columns"].append(col)

        # Date
        if pd.api.types.is_datetime64_any_dtype(df[column]):
            profile["date_columns"].append(col)

        else:
            # Try detecting dates automatically
            if any(word in lower for word in [
                "date",
                "time",
                "month",
                "year",
                "day"
            ]):
                try:
                    converted = pd.to_datetime(
                        df[column],
                        errors="coerce"
                    )

                    if converted.notna().mean() > 0.7:
                        profile["date_columns"].append(col)

                except Exception:
                    pass

    # ---------------------------------------------------------
    # Detect business columns
    # ---------------------------------------------------------

    for column in df.columns:

        col = str(column).strip()
        lower = col.lower()

        # Revenue / Sales
        if profile["revenue_column"] is None:
            if any(word in lower for word in [
                "revenue",
                "sales",
                "sale",
                "turnover",
                "income"
            ]):
                if pd.api.types.is_numeric_dtype(df[column]):
                    profile["revenue_column"] = col

        # Profit
        if profile["profit_column"] is None:
            if "profit" in lower or "margin" in lower:
                if pd.api.types.is_numeric_dtype(df[column]):
                    profile["profit_column"] = col

        # Cost
        if profile["cost_column"] is None:
            if any(word in lower for word in [
                "cost",
                "expense",
                "spend"
            ]):
                if pd.api.types.is_numeric_dtype(df[column]):
                    profile["cost_column"] = col

        # Orders
        if profile["orders_column"] is None:
            if any(word in lower for word in [
                "order",
                "orders",
                "transaction",
                "transactions"
            ]):
                if pd.api.types.is_numeric_dtype(df[column]):
                    profile["orders_column"] = col

        # Quantity
        if profile["quantity_column"] is None:
            if any(word in lower for word in [
                "quantity",
                "qty",
                "units",
                "volume"
            ]):
                if pd.api.types.is_numeric_dtype(df[column]):
                    profile["quantity_column"] = col

    return profile