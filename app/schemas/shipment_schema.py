from pydantic import BaseModel, ConfigDict
from datetime import date

class ShipmentCreate(BaseModel):
    product_id: int
    warehouse_id: int
    quantity: int
    shipment_date: date


class ShipmentResponse(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    quantity: int
    shipment_date: date

    model_config = ConfigDict(from_attributes=True)