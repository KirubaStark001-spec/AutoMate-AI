import pandas as pd
from database.db import get_connection


def get_sales_data():
    connection = get_connection()

    try:
        query = """
            SELECT
                oi.part_id,
                oi.part_name,
                oi.quantity,
                oi.price,
                oi.subtotal,
                o.created_at,
                o.status
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE o.status != 'Cancelled'
            ORDER BY o.created_at
        """

        df = pd.read_sql_query(query, connection)

        if df.empty:
            return df

        df["created_at"] = pd.to_datetime(df["created_at"])
        df["quantity"] = pd.to_numeric(df["quantity"])
        df["subtotal"] = pd.to_numeric(df["subtotal"])

        return df

    finally:
        connection.close()


def get_sales_summary():
    df = get_sales_data()

    if df.empty:
        return {
            "total_revenue": 0,
            "total_orders": 0,
            "total_quantity": 0,
            "best_selling_product": "No sales yet",
            "daily_sales": []
        }

    total_revenue = float(df["subtotal"].sum())
    total_quantity = int(df["quantity"].sum())

    connection = get_connection()
    try:
        total_orders = connection.execute("""
            SELECT COUNT(*)
            FROM orders
            WHERE status != 'Cancelled'
        """).fetchone()[0]
    finally:
        connection.close()

    product_sales = (
        df.groupby("part_name")["quantity"]
        .sum()
        .sort_values(ascending=False)
    )

    best_selling_product = product_sales.index[0]

    daily_sales = (
        df.groupby(df["created_at"].dt.date)["subtotal"]
        .sum()
        .reset_index()
    )

    daily_sales.columns = ["date", "sales"]

    daily_sales["date"] = daily_sales["date"].astype(str)

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": int(total_orders),
        "total_quantity": total_quantity,
        "best_selling_product": best_selling_product,
        "daily_sales": daily_sales.to_dict(orient="records")
    }


if __name__ == "__main__":
    summary = get_sales_summary()

    print("\nAUTOMATE AI - SALES ANALYTICS")
    print("=" * 40)
    print("Total Revenue: ₹", summary["total_revenue"])
    print("Total Orders:", summary["total_orders"])
    print("Total Quantity Sold:", summary["total_quantity"])
    print("Best Selling Product:", summary["best_selling_product"])

    print("\nDAILY SALES")
    for item in summary["daily_sales"]:
        print(item["date"], "| ₹", item["sales"])
