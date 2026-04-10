import pandas as pd
import random
from datetime import datetime
from app.database import SessionLocal
from app.models.product import Product
from app.models.sales import Sales
from app.models.inventory import Inventory
from app.models.warehouse import Warehouse
from app.models.shipment import Shipment

db = SessionLocal()

print("Loading CSV files...")

train = pd.read_csv("train.csv")
features = pd.read_csv("features.csv")

print("Merging datasets...")

data = pd.merge(train, features, on=["Store", "Date", "IsHoliday"])
data["Date"] = pd.to_datetime(data["Date"])

# Keep only selected departments
data = data[data["Dept"].isin([1, 2, 3, 4, 5])]

# =========================================================
# CREATE WAREHOUSES
# =========================================================

if not db.query(Warehouse).first():
    warehouses = [
        Warehouse(name="Central Warehouse", location="New York"),
        Warehouse(name="West Warehouse", location="California"),
        Warehouse(name="South Warehouse", location="Texas")
    ]
    db.add_all(warehouses)
    db.commit()

warehouse_list = db.query(Warehouse).all()

# =========================================================
# CREATE PRODUCTS
# =========================================================

if not db.query(Product).first():
    for dept in sorted(data["Dept"].unique()):
        product = Product(
            name=f"Dept_{dept}",
            sku=f"SKU_{dept}",
            category="Retail",
            unit_price=random.uniform(20, 50),
            description=f"Walmart Department {dept}"
        )
        db.add(product)
    db.commit()

products = db.query(Product).filter(Product.sku.like("SKU_%")).all()

dept_map = {
    int(p.sku.split("_")[1]): p
    for p in products
}

# =========================================================
# INSERT SALES DATA
# =========================================================

print("Inserting sales data...")

for _, row in data.iterrows():

    product = dept_map[row["Dept"]]
    price = product.unit_price

    # Convert revenue → quantity
    quantity = row["Weekly_Sales"] / price

    sale = Sales(
        product_id=product.id,
        sale_date=row["Date"],
        quantity=quantity,
        holiday_flag=row["IsHoliday"],
        temperature=row["Temperature"],
        fuel_price=row["Fuel_Price"]
    )

    db.add(sale)

db.commit()

# =========================================================
# INITIALIZE INVENTORY
# =========================================================

print("Initializing inventory...")

for product in products:
    for warehouse in warehouse_list:
        inventory = Inventory(
            product_id=product.id,
            warehouse_id=warehouse.id,
            quantity=random.randint(500, 2000),
            reorder_point=300,
            avg_weekly_demand=random.uniform(100, 300)
        )
        db.add(inventory)

db.commit()

# =========================================================
# CREATE SAMPLE SHIPMENTS
# =========================================================

print("Creating shipments...")

for product in products:
    shipment = Shipment(
        product_id=product.id,
        warehouse_id=random.choice(warehouse_list).id,
        quantity_received=random.randint(200, 1000),
        shipment_date=datetime.utcnow().date()
    )
    db.add(shipment)

db.commit()

print(" FULL SUPPLY CHAIN DATA SEEDED SUCCESSFULLY!")