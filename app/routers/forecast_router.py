from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.sales import Sales
from app.schemas.forecast_schema import ScenarioInput
from ml.prophet_model import train_and_forecast, calculate_accuracy

router = APIRouter(prefix="/forecast", tags=["Forecast"])


# =========================
# MAIN FORECAST
# =========================
@router.get("/{product_id}")
def forecast_demand(
    product_id: int,
    periods: int = 12,
    model_type: str = "advanced",
    db: Session = Depends(get_db)
):

    sales = db.query(Sales).filter(
        Sales.product_id == product_id
    ).all()

    if not sales:
        raise HTTPException(status_code=404, detail="No sales data available")

    data = [
        {
            "sale_date": sale.sale_date,
            "quantity": sale.quantity,
            "temperature": sale.temperature,
            "fuel_price": sale.fuel_price
        }
        for sale in sales
    ]

    forecast = train_and_forecast(
        data=data,
        periods=periods,
        model_type=model_type
    )

    return {
        "product_id": product_id,
        "forecast_weeks": periods,
        "model_type": model_type,
        "predictions": forecast
    }


# =========================
# FORECAST ACCURACY
# =========================
@router.get("/accuracy/{product_id}")
def forecast_accuracy(product_id: int, db: Session = Depends(get_db)):

    sales = db.query(Sales).filter(
        Sales.product_id == product_id
    ).all()

    if not sales:
        raise HTTPException(status_code=404, detail="No sales data available")

    data = [
        {
            "sale_date": sale.sale_date,
            "quantity": sale.quantity,
            "temperature": sale.temperature,
            "fuel_price": sale.fuel_price
        }
        for sale in sales
    ]

    return calculate_accuracy(data)


# =========================
# FORECAST DETAILS
# =========================
@router.get("/details/{product_id}")
def forecast_details(product_id: int, periods: int = 12, db: Session = Depends(get_db)):

    sales = db.query(Sales).filter(
        Sales.product_id == product_id
    ).all()

    if not sales:
        raise HTTPException(status_code=404, detail="No sales data available")

    data = [
        {
            "sale_date": sale.sale_date,
            "quantity": sale.quantity,
            "temperature": sale.temperature,
            "fuel_price": sale.fuel_price
        }
        for sale in sales
    ]

    forecast = train_and_forecast(data=data, periods=periods)

    return [
        {
            "week": i + 1,
            "ds": item["ds"],
            "predicted_demand": item["yhat"]
        }
        for i, item in enumerate(forecast)
    ]


# =========================
# SCENARIO FORECAST
# =========================
@router.post("/scenario/{product_id}")
def scenario_forecast(
    product_id: int,
    scenario: ScenarioInput,
    db: Session = Depends(get_db)
):

    sales = db.query(Sales).filter(
        Sales.product_id == product_id
    ).all()

    if not sales:
        raise HTTPException(status_code=404, detail="No sales data available")

    data = [
        {
            "sale_date": sale.sale_date,
            "quantity": sale.quantity,
            "temperature": sale.temperature,
            "fuel_price": sale.fuel_price
        }
        for sale in sales
    ]

    forecast = train_and_forecast(
        data=data,
        periods=scenario.periods,
        model_type="advanced",
        temperature_override=scenario.temperature,
        fuel_override=scenario.fuel_price
    )

    return {
        "product_id": product_id,
        "scenario_temperature": scenario.temperature,
        "scenario_fuel_price": scenario.fuel_price,
        "predictions": forecast
    }