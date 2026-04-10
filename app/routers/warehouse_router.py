from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.warehouse import Warehouse
from app.schemas.warehouse_schema import WarehouseCreate

router = APIRouter(prefix="/warehouses", tags=["Warehouses"])

@router.post("/")
def create_warehouse(data: WarehouseCreate, db: Session = Depends(get_db)):
    warehouse = Warehouse(**data.dict())
    db.add(warehouse)
    db.commit()
    db.refresh(warehouse)
    return warehouse


@router.get("/")
def get_all_warehouses(db: Session = Depends(get_db)):
    return db.query(Warehouse).all()

@router.get("/{warehouse_id}")
def get_warehouse(warehouse_id: int, db: Session = Depends(get_db)):
    return db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()

@router.delete("/{warehouse_id}")
def delete_warehouse(warehouse_id: int, db: Session = Depends(get_db)):
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        return {"error": "Warehouse not found"}
    db.delete(warehouse)
    db.commit()
    return {"message": "Warehouse deleted"}

