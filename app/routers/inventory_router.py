from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.inventory import Inventory
from app.schemas.inventory_schema import InventoryCreate

router = APIRouter(prefix="/inventory", tags=["Inventory"])

@router.post("/")
def create_inventory(data: InventoryCreate, db: Session = Depends(get_db)):

    new_inventory = Inventory(**data.dict())
    db.add(new_inventory)
    db.commit()
    db.refresh(new_inventory)

    return new_inventory

@router.get("/")
def get_all_inventory(db: Session = Depends(get_db)):
    return db.query(Inventory).all()

@router.get("/product/{product_id}")
def get_inventory_by_product(product_id: int, db: Session = Depends(get_db)):
    return db.query(Inventory).filter(
        Inventory.product_id == product_id
    ).all()

@router.put("/{inventory_id}")
def update_inventory(inventory_id: int, data: InventoryCreate, db: Session = Depends(get_db)):

    inventory = db.query(Inventory).filter(
        Inventory.id == inventory_id
    ).first()

    if not inventory:
        return {"error": "Inventory not found"}

    inventory.quantity = data.quantity
    db.commit()
    db.refresh(inventory)

    return inventory

@router.delete("/{inventory_id}")
def delete_inventory(inventory_id: int, db: Session = Depends(get_db)):

    inventory = db.query(Inventory).filter(
        Inventory.id == inventory_id
    ).first()

    if not inventory:
        return {"error": "Inventory not found"}

    db.delete(inventory)
    db.commit()

    return {"message": "Inventory deleted"}

@router.get("/alerts")
def inventory_alerts(db: Session = Depends(get_db)):

    inventories = db.query(Inventory).all()

    alerts = []

    for item in inventories:
        if item.quantity <= item.reorder_point:
            status = "CRITICAL" if item.quantity < item.reorder_point * 0.5 else "LOW STOCK"

            alerts.append({
                "product_id": item.product_id,
                "current_stock": item.quantity,
                "reorder_point": item.reorder_point,
                "status": status
            })

    return alerts

@router.get("/reorder-check/{product_id}")
def reorder_check(product_id: int, db: Session = Depends(get_db)):

    inventory = db.query(Inventory).filter(
        Inventory.product_id == product_id
    ).first()

    if not inventory:
        return {"error": "Inventory not found"}

    forecasted_demand = inventory.avg_weekly_demand * 4  # 1 month assumption
    safety_stock = forecasted_demand * 0.2
    reorder_point = forecasted_demand + safety_stock

    reorder_required = inventory.quantity < reorder_point
    suggested_order_quantity = max(0, reorder_point - inventory.quantity)

    return {
        "current_stock": inventory.quantity,
        "forecasted_demand": forecasted_demand,
        "safety_stock": safety_stock,
        "reorder_point": reorder_point,
        "reorder_required": reorder_required,
        "suggested_order_quantity": round(suggested_order_quantity, 2),
        "days_of_cover": round(inventory.quantity / inventory.avg_weekly_demand, 2)
    }

@router.get("/reorder-summary")
def reorder_summary(db: Session = Depends(get_db)):

    inventories = db.query(Inventory).all()

    priority_list = []

    for item in inventories:

        forecasted_demand = item.avg_weekly_demand * 4
        safety_stock = forecasted_demand * 0.2
        reorder_point = forecasted_demand + safety_stock

        if item.quantity < reorder_point:
            gap = reorder_point - item.quantity

            priority_list.append({
                "product_id": item.product_id,
                "current_stock": item.quantity,
                "reorder_point": reorder_point,
                "gap": gap
            })

    # Sort by biggest shortage
    priority_list.sort(key=lambda x: x["gap"], reverse=True)

    return priority_list[:4]

@router.get("/overview")
def inventory_overview(page: int = 1, limit: int = 50, db: Session = Depends(get_db)):

    offset = (page - 1) * limit

    inventories = db.query(Inventory).offset(offset).limit(limit).all()

    return inventories