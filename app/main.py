from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base

from app.routers import (
    product_router,
    warehouse_router,
    sales_router,
    shipment_router,
    inventory_router,
    forecast_router,
    dashboard_router,
    analytics_router
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Supply Chain System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(product_router.router)
app.include_router(warehouse_router.router)
app.include_router(sales_router.router)
app.include_router(shipment_router.router)
app.include_router(inventory_router.router)
app.include_router(forecast_router.router)
app.include_router(dashboard_router.router)
app.include_router(analytics_router.router)