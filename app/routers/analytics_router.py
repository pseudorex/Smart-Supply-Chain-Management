from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.database import get_db
from app.models.sales import Sales
from app.models.product import Product

router = APIRouter(prefix="/analytics", tags=["Analytics"])


# Sales Trend (Last N Weeks)
@router.get("/sales-trend")
def sales_trend(weeks: int = 52, db: Session = Depends(get_db)):

    start_date = datetime.utcnow() - timedelta(weeks=weeks)

    data = db.query(
        func.date(Sales.sale_date).label("date"),
        func.sum(Sales.quantity * Product.unit_price).label("total_sales")
    ).join(
        Product, Sales.product_id == Product.id
    ).filter(
        Sales.sale_date >= start_date
    ).group_by(
        func.date(Sales.sale_date)
    ).order_by(
        func.date(Sales.sale_date)
    ).all()

    return [
        {
            "date": row.date.isoformat() if row.date else None,
            "total_sales": float(row.total_sales or 0)
        }
        for row in data
    ]


# Top Products by Quantity Sold
@router.get("/top-products")
def top_products(limit: int = 5, db: Session = Depends(get_db)):

    data = db.query(
        Product.name,
        func.sum(Sales.quantity).label("total_quantity")
    ).join(
        Sales, Sales.product_id == Product.id
    ).group_by(
        Product.name
    ).order_by(
        func.sum(Sales.quantity).desc()
    ).limit(limit).all()

    return [
        {"product": row.name, "total_quantity": row.total_quantity}
        for row in data
    ]


# Revenue Distribution by Category
@router.get("/revenue-distribution")
def revenue_distribution(db: Session = Depends(get_db)):

    data = db.query(
        Product.category,
        func.sum(Sales.quantity * Product.unit_price).label("revenue")
    ).join(
        Sales, Sales.product_id == Product.id
    ).group_by(
        Product.category
    ).all()

    return [
        {"category": row.category, "revenue": row.revenue or 0}
        for row in data
    ]