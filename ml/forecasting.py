import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from ml.sales_prediction import get_sales_data


MIN_TRAINING_SAMPLES = 14


def prepare_daily_sales():
    """
    Convert actual order-item sales into daily sales data.
    Cancelled orders are already excluded by get_sales_data().
    """

    df = get_sales_data()

    if df.empty:
        return pd.Series(dtype=float)

    daily_sales = (
        df.set_index("created_at")["subtotal"]
        .resample("D")
        .sum()
    )

    return daily_sales


def create_features(daily_sales):
    """
    Create time-series features using historical sales.
    """

    data = pd.DataFrame(index=daily_sales.index)

    data["sales"] = daily_sales
    data["lag_1"] = daily_sales.shift(1)
    data["lag_7"] = daily_sales.shift(7)

    data["rolling_mean_7"] = (
        daily_sales.shift(1)
        .rolling(window=7)
        .mean()
    )

    data["day_of_week"] = daily_sales.index.dayofweek
    data["month"] = daily_sales.index.month

    return data.dropna()


def train_sales_model():
    """
    Train Random Forest only when enough historical
    daily sales observations are available.
    """

    daily_sales = prepare_daily_sales()

    if daily_sales.empty:
        return {
            "success": False,
            "message": "No sales data available.",
            "training_samples": 0
        }

    dataset = create_features(daily_sales)

    if len(dataset) < MIN_TRAINING_SAMPLES:
        return {
            "success": False,
            "message": (
                "Insufficient sales history. "
                "Collect more real daily sales before training."
            ),
            "training_samples": len(dataset),
            "required_samples": MIN_TRAINING_SAMPLES,
            "available_days": len(daily_sales)
        }

    feature_columns = [
        "lag_1",
        "lag_7",
        "rolling_mean_7",
        "day_of_week",
        "month"
    ]

    X = dataset[feature_columns]
    y = dataset["sales"]

    # Chronological evaluation: train on older data,
    # evaluate on the most recent observations.
    test_size = max(1, int(len(dataset) * 0.2))

    X_train = X.iloc[:-test_size]
    X_test = X.iloc[-test_size:]

    y_train = y.iloc[:-test_size]
    y_test = y.iloc[-test_size:]

    evaluation_model = RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        min_samples_leaf=2
    )

    evaluation_model.fit(X_train, y_train)

    predictions = evaluation_model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    # Train final model using all available historical data.
    final_model = RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        min_samples_leaf=2
    )

    final_model.fit(X, y)

    return {
        "success": True,
        "message": "Random Forest model trained successfully.",
        "model": final_model,
        "features": feature_columns,
        "mae": round(float(mae), 2),
        "training_samples": len(dataset),
        "available_days": len(daily_sales)
    }


def predict_next_7_days(model_result):
    """
    Generate recursive forecasts for the next seven days.
    """

    if not model_result["success"]:
        return []

    daily_sales = prepare_daily_sales()

    model = model_result["model"]
    feature_columns = model_result["features"]

    history = daily_sales.tolist()
    last_date = daily_sales.index[-1]

    forecasts = []

    for day in range(1, 8):

        next_date = last_date + pd.Timedelta(days=day)

        features = pd.DataFrame([{
            "lag_1": history[-1],
            "lag_7": history[-7],
            "rolling_mean_7": sum(history[-7:]) / 7,
            "day_of_week": next_date.dayofweek,
            "month": next_date.month
        }])

        features = features[feature_columns]

        predicted_sales = float(model.predict(features)[0])

        # Sales cannot be negative.
        predicted_sales = max(0, predicted_sales)

        forecasts.append({
            "date": next_date.strftime("%Y-%m-%d"),
            "predicted_sales": round(predicted_sales, 2)
        })

        # Use the prediction as history for the next forecast.
        history.append(predicted_sales)

    return forecasts


if __name__ == "__main__":

    print("\nAUTOMATE AI - RANDOM FOREST SALES FORECAST")
    print("=" * 50)

    result = train_sales_model()

    print("Training samples:", result["training_samples"])

    if result["success"]:

        print("Model:", result["message"])
        print("Mean Absolute Error: ₹", result["mae"])

        forecasts = predict_next_7_days(result)

        print("\nNEXT 7 DAYS SALES FORECAST")
        print("-" * 40)

        for item in forecasts:
            print(
                item["date"],
                "| Predicted Sales: ₹",
                item["predicted_sales"]
            )

    else:

        print("Model Status: NOT TRAINED")
        print("Reason:", result["message"])

        if "available_days" in result:
            print("Available calendar days:", result["available_days"])

        if "required_samples" in result:
            print("Required training samples:", result["required_samples"])

