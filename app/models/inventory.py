from sqlalchemy import Column, Integer, ForeignKey, Float
from app.database import Base

class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"))
    quantity = Column(Integer)
    reorder_point = Column(Float, default=0)
    avg_weekly_demand = Column(Float, default=0)