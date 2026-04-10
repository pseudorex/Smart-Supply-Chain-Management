from pydantic import BaseModel
from datetime import date

class SaleCreate(BaseModel):
    product_id: int
    quantity_sold: int
    sale_date: date