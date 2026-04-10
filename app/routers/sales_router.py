from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.sales import Sales
from app.schemas.sales_schema import SaleCreate
from app.models.inventory import Inventory

router = APIRouter(prefix="/sales", tags=["Sales"])

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.sales import Sales
from app.schemas.sales_schema import SaleCreate
from app.models.inventory import Inventory

router = APIRouter(prefix="/sales", tags=["Sales"])


# helper functions
def get_last_values(db, product_id):
    last_sale = db.query(Sales).filter(
        Sales.product_id == product_id,
        Sales.temperature != None,
        Sales.fuel_price != None
    ).order_by(Sales.sale_date.desc()).first()

    if last_sale:
        return last_sale.temperature, last_sale.fuel_price

    return 30.0, 100.0  # fallback


def is_holiday(d):
    return 1 if d.weekday() >= 5 else 0


@router.post("/")
def create_sale(data: SaleCreate, db: Session = Depends(get_db)):

    stock = db.query(Inventory).filter(
        Inventory.product_id == data.product_id,
        Inventory.quantity >= data.quantity_sold
    ).first()

    if not stock:
        raise HTTPException(status_code=400, detail="Not enough stock available")

    # reduce stock
    stock.quantity -= data.quantity_sold

    # auto-fill values
    temperature, fuel_price = get_last_values(db, data.product_id)

    new_sale = Sales(
        product_id=data.product_id,
        quantity=data.quantity_sold,
        sale_date=data.sale_date,
        temperature=temperature,
        fuel_price=fuel_price,
        holiday_flag=is_holiday(data.sale_date)
    )

    db.add(new_sale)
    db.commit()
    db.refresh(new_sale)

    return new_sale


@router.get("/")
def get_all_sales(db: Session = Depends(get_db)):
    return db.query(Sales).order_by(Sales.sale_date.desc()).limit(10).all()

@router.get("/product/{product_id}")
def get_sales_by_product(product_id: int, db: Session = Depends(get_db)):
    return db.query(Sales).filter(
        Sales.product_id == product_id
    ).all()

from datetime import date

@router.get("/report/")
def get_sales_report(start_date: date, end_date: date, db: Session = Depends(get_db)):
    return db.query(Sales).filter(
        Sales.sale_date >= start_date,
        Sales.sale_date <= end_date
    ).all()