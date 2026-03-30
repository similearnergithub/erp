from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.purchase_order import PurchaseOrder, PurchaseOrderItem
from app.models.vendor import Vendor
from app.schemas.purchase_order import PurchaseOrderCreate


TAX_RATE = Decimal("0.05")


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def create_purchase_order(db: Session, payload: PurchaseOrderCreate) -> PurchaseOrder:
    vendor = db.query(Vendor).filter(Vendor.id == payload.vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    existing = db.query(PurchaseOrder).filter(PurchaseOrder.reference_no == payload.reference_no).first()
    if existing:
        raise HTTPException(status_code=400, detail="Reference number already exists")

    subtotal = Decimal("0.00")
    item_models: list[PurchaseOrderItem] = []

    for item in payload.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        if product.stock_level < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {product.name}")

        line_total = _money(Decimal(product.unit_price) * item.quantity)
        subtotal += line_total

        product.stock_level -= item.quantity

        item_models.append(
            PurchaseOrderItem(
                product_id=product.id,
                quantity=item.quantity,
                unit_price=_money(Decimal(product.unit_price)),
                line_total=line_total,
            )
        )

    subtotal = _money(subtotal)
    tax_amount = _money(subtotal * TAX_RATE)
    total_amount = _money(subtotal + tax_amount)

    po = PurchaseOrder(
        reference_no=payload.reference_no,
        vendor_id=payload.vendor_id,
        status=payload.status,
        subtotal_amount=subtotal,
        tax_amount=tax_amount,
        total_amount=total_amount,
        items=item_models,
    )

    try:
        db.add(po)
        db.commit()
        db.refresh(po)
        return po
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create purchase order: {exc}") from exc
