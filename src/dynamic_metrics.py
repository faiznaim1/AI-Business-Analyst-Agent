import pandas as pd


def calculate_dynamic_metrics(df, profile):
    """
    Calculate business metrics dynamically based on
    detected columns.
    """

    metrics = {
        "total_revenue": None,
        "total_profit": None,
        "total_orders": None,
        "total_quantity": None,
        "average_order_value": None,
        "profit_margin": None,
    }

    revenue_col = profile.get("revenue_column")
    profit_col = profile.get("profit_column")
    orders_col = profile.get("orders_column")
    quantity_col = profile.get("quantity_column")

    # ---------------------------------------------------------
    # Revenue
    # ---------------------------------------------------------

    if revenue_col and revenue_col in df.columns:

        revenue = pd.to_numeric(
            df[revenue_col],
            errors="coerce"
        ).fillna(0)

        metrics["total_revenue"] = revenue.sum()

    # ---------------------------------------------------------
    # Profit
    # ---------------------------------------------------------

    if profit_col and profit_col in df.columns:

        profit = pd.to_numeric(
            df[profit_col],
            errors="coerce"
        ).fillna(0)

        metrics["total_profit"] = profit.sum()

    # ---------------------------------------------------------
    # Orders
    # ---------------------------------------------------------

    if orders_col and orders_col in df.columns:

        orders = pd.to_numeric(
            df[orders_col],
            errors="coerce"
        ).fillna(0)

        metrics["total_orders"] = orders.sum()

    # ---------------------------------------------------------
    # Quantity
    # ---------------------------------------------------------

    if quantity_col and quantity_col in df.columns:

        quantity = pd.to_numeric(
            df[quantity_col],
            errors="coerce"
        ).fillna(0)

        metrics["total_quantity"] = quantity.sum()

    # ---------------------------------------------------------
    # Average Order Value
    # ---------------------------------------------------------

    if (
        metrics["total_revenue"] is not None
        and metrics["total_orders"] is not None
        and metrics["total_orders"] != 0
    ):

        metrics["average_order_value"] = (
            metrics["total_revenue"]
            / metrics["total_orders"]
        )

    # ---------------------------------------------------------
    # Profit Margin
    # ---------------------------------------------------------

    if (
        metrics["total_profit"] is not None
        and metrics["total_revenue"] is not None
        and metrics["total_revenue"] != 0
    ):

        metrics["profit_margin"] = (
            metrics["total_profit"]
            / metrics["total_revenue"]
        ) * 100

    return metrics