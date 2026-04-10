from sqlalchemy import Column, Integer, ForeignKey, Date
from app.database import Base

class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"))
    quantity_received = Column(Integer)
    shipment_date = Column(Date)