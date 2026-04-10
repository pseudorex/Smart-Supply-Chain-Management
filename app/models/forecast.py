from sqlalchemy import Column, Integer, Date, Float, ForeignKey
from app.database import Base

class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    forecast_date = Column(Date)
    predicted_demand = Column(Float)