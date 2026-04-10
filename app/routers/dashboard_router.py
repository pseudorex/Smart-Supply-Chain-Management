from fastapi import APIRouter
from sqlalchemy.orm import Session
from app.database import get_db
from fastapi import Depends
from app.models.product import Product
from app.models.sales import Sales
from app.models.inventory import Inventory
from sqlalchemy import func

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    total_products = db.query(Product).count()
    total_sales_records = db.query(Sales).count()

    total_revenue = db.query(func.sum(Sales.quantity * Product.unit_price)).join(Product, Sales.product_id == Product.id).scalar() or 0

    avg_weekly_demand = db.query(func.avg(Sales.quantity)).scalar() or 0

    critical_products = db.query(Inventory).filter(Inventory.quantity < 1000).count()

    products_needing_reorder = db.query(Inventory).filter(
        Inventory.quantity < Inventory.reorder_point
    ).count()

    return {
        "total_products": total_products,
        "total_sales_records": total_sales_records,
        "average_weekly_demand": avg_weekly_demand,
        "total_revenue": total_revenue,
        "products_needing_reorder": products_needing_reorder,
        "critical_products": critical_products
    }