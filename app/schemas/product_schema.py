from pydantic import BaseModel

class ProductCreate(BaseModel):
    name: str
    sku: str
    category: str
    unit_price: float
    description: str | None = None

class ProductResponse(ProductCreate):
    id: int

    class Config:
        orm_mode = True