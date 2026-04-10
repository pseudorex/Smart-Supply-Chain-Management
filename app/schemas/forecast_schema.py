from pydantic import BaseModel

class ForecastResponse(BaseModel):
    product_id: int
    predicted_demand: float

class ScenarioInput(BaseModel):
    temperature: float
    fuel_price: float
    periods: int = 12