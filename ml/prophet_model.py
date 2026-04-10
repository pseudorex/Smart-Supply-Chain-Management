from prophet import Prophet
import pandas as pd
from sklearn.metrics import mean_absolute_percentage_error, mean_squared_error
import numpy as np


def train_and_forecast(
    data,
    periods=12,
    model_type="advanced",
    temperature_override=None,
    fuel_override=None
):

    df = pd.DataFrame(data)

    if df.empty:
        return []

    df = df.rename(columns={
        "sale_date": "ds",
        "quantity": "y"
    })

    df["ds"] = pd.to_datetime(df["ds"])

    # Apply scenario overrides
    if temperature_override is not None:
        df["temperature"] = temperature_override

    if fuel_override is not None:
        df["fuel_price"] = fuel_override

    # =========================
    # BASIC MODEL
    # =========================
    if model_type == "basic":

        avg = df["y"].mean()

        future_dates = pd.date_range(
            start=df["ds"].max(),
            periods=periods + 1,
            freq="W"
        )[1:]

        result = [
            {
                "ds": str(date.date()),
                "yhat": avg,
                "yhat_lower": avg * 0.9,
                "yhat_upper": avg * 1.1
            }
            for date in future_dates
        ]

        return result

    # =========================
    # ADVANCED MODEL (PROPHET)
    # =========================
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=False,
        daily_seasonality=False
    )

    model.add_regressor("temperature")
    model.add_regressor("fuel_price")

    model.fit(df)

    future = model.make_future_dataframe(periods=periods, freq="W")

    future["temperature"] = df["temperature"].mean()
    future["fuel_price"] = df["fuel_price"].mean()

    forecast = model.predict(future)

    result = forecast.tail(periods)[
        ["ds", "yhat", "yhat_lower", "yhat_upper"]
    ]

    result["ds"] = result["ds"].dt.date

    return result.to_dict(orient="records")


# =========================
# FORECAST ACCURACY
# =========================
def calculate_accuracy(data):

    df = pd.DataFrame(data)

    if len(df) < 10:
        return {"error": "Not enough data to calculate accuracy"}

    df = df.rename(columns={
        "sale_date": "ds",
        "quantity": "y"
    })

    df["ds"] = pd.to_datetime(df["ds"])

    train_size = int(len(df) * 0.8)

    train = df.iloc[:train_size]
    test = df.iloc[train_size:]

    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=False,
        daily_seasonality=False
    )

    model.add_regressor("temperature")
    model.add_regressor("fuel_price")

    model.fit(train)

    future = model.make_future_dataframe(periods=len(test), freq="W")

    future["temperature"] = df["temperature"].mean()
    future["fuel_price"] = df["fuel_price"].mean()

    forecast = model.predict(future)

    y_true = test["y"]
    y_pred = forecast["yhat"][-len(test):]

    mape = mean_absolute_percentage_error(y_true, y_pred) * 100
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    return {
        "mape": round(mape, 2),
        "rmse": round(rmse, 2)
    }