from starlette.middleware.sessions import SessionMiddleware

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import auth, products, purchase_orders, ui, vendors
from app.core.config import settings
from app.db.base import Base
from app.db.database import SessionLocal, engine
from app.models.product import Product
from app.models.vendor import Vendor


Base.metadata.create_all(bind=engine)


def seed_initial_data() -> None:
    db = SessionLocal()
    try:
        default_vendors = [
            Vendor(name="Alpha Supplies", contact="alpha@example.com", rating=4.5),
            Vendor(name="Greenline Traders", contact="greenline@example.com", rating=4.2),
            Vendor(name="BluePeak Distributors", contact="bluepeak@example.com", rating=4.6),
            Vendor(name="IronBridge Components", contact="ironbridge@example.com", rating=4.3),
            Vendor(name="Nova Industrial Hub", contact="nova@example.com", rating=4.7),
        ]
        existing_vendor_names = {name for (name,) in db.query(Vendor.name).all()}
        for vendor in default_vendors:
            if vendor.name not in existing_vendor_names:
                db.add(vendor)

        default_products = [
            Product(
                name="Industrial Gloves",
                sku="SKU-GL-001",
                category="Safety",
                unit_price=50.00,
                stock_level=250,
            ),
            Product(
                name="Steel Bolts Pack",
                sku="SKU-BT-002",
                category="Hardware",
                unit_price=120.00,
                stock_level=180,
            ),
            Product(
                name="Hydraulic Pump",
                sku="SKU-HP-003",
                category="Machinery",
                unit_price=1500.00,
                stock_level=30,
            ),
            Product(
                name="Safety Helmet",
                sku="SKU-SH-004",
                category="Safety",
                unit_price=85.00,
                stock_level=120,
            ),
            Product(
                name="Copper Wiring Roll",
                sku="SKU-CW-005",
                category="Electrical",
                unit_price=320.00,
                stock_level=75,
            ),
            Product(
                name="Lubricant Oil 20L",
                sku="SKU-LO-006",
                category="Maintenance",
                unit_price=210.00,
                stock_level=95,
            ),
            Product(
                name="Pneumatic Drill",
                sku="SKU-PD-007",
                category="Tools",
                unit_price=980.00,
                stock_level=28,
            ),
            Product(
                name="Conveyor Belt Segment",
                sku="SKU-CB-008",
                category="Machinery",
                unit_price=670.00,
                stock_level=40,
            ),
        ]
        existing_product_skus = {sku for (sku,) in db.query(Product.sku).all()}
        for product in default_products:
            if product.sku not in existing_product_skus:
                db.add(product)

        db.commit()
    finally:
        db.close()


seed_initial_data()

app = FastAPI(title=settings.app_name)
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(ui.router)
app.include_router(auth.router)
app.include_router(vendors.router)
app.include_router(products.router)
app.include_router(purchase_orders.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
