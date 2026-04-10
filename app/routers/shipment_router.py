from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.shipment import Shipment
from app.models.inventory import Inventory
from app.schemas.shipment_schema import ShipmentCreate

router = APIRouter(prefix="/shipments", tags=["Shipments"])

@router.post("/")
def create_shipment(data: ShipmentCreate, db: Session = Depends(get_db)):

    # ✅ FIXED mapping
    shipment = Shipment(
        product_id=data.product_id,
        warehouse_id=data.warehouse_id,
        quantity_received=data.quantity,   # 🔥 FIX HERE
        shipment_date=data.shipment_date
    )

    db.add(shipment)

    # Increase inventory
    stock = db.query(Inventory).filter(
        Inventory.product_id == data.product_id,
        Inventory.warehouse_id == data.warehouse_id
    ).first()

    if stock:
        stock.quantity += data.quantity
    else:
        new_stock = Inventory(
            product_id=data.product_id,
            warehouse_id=data.warehouse_id,
            quantity=data.quantity
        )
        db.add(new_stock)

    db.commit()
    db.refresh(shipment)

    return shipment

@router.get("/")
def get_all_shipments(db: Session = Depends(get_db)):
    return db.query(Shipment).all()

