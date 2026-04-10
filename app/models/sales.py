from sqlalchemy import Column, Integer, Date, ForeignKey, Float, Boolean, Date
from app.database import Base

class Sales(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    sale_date = Column(Date)
    quantity = Column(Float)
    holiday_flag = Column(Boolean)
    temperature = Column(Float)
    fuel_price = Column(Float)