from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.db.database import get_db
from app.models.purchase_order import PurchaseOrder, PurchaseOrderItem
from app.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderItemRead,
    PurchaseOrderRead,
    PurchaseOrderSummary,
)
from app.services.auth_service import get_current_user
from app.services.po_service import create_purchase_order


router = APIRouter(prefix="/api/purchase-orders", tags=["purchase-orders"])


@router.get("", response_model=list[PurchaseOrderSummary])
def list_purchase_orders(db: Session = Depends(get_db), _=Depends(get_current_user)):
    orders = (
        db.query(PurchaseOrder)
        .options(joinedload(PurchaseOrder.vendor))
        .order_by(PurchaseOrder.created_at.desc())
        .all()
    )
    return [
        PurchaseOrderSummary(
            id=po.id,
            reference_no=po.reference_no,
            vendor_name=po.vendor.name,
            status=po.status,
            total_amount=po.total_amount,
        )
        for po in orders
    ]


@router.get("/{po_id}", response_model=PurchaseOrderRead)
def get_purchase_order(po_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    po = (
        db.query(PurchaseOrder)
        .options(
            joinedload(PurchaseOrder.vendor),
            joinedload(PurchaseOrder.items).joinedload(PurchaseOrderItem.product),
        )
        .filter(PurchaseOrder.id == po_id)
        .first()
    )
    if not po:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Purchase order not found")

    items = [
        PurchaseOrderItemRead(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product.name,
            quantity=item.quantity,
            unit_price=item.unit_price,
            line_total=item.line_total,
        )
        for item in po.items
    ]

    return PurchaseOrderRead(
        id=po.id,
        reference_no=po.reference_no,
        vendor_id=po.vendor_id,
        vendor_name=po.vendor.name,
        status=po.status,
        subtotal_amount=po.subtotal_amount,
        tax_amount=po.tax_amount,
        total_amount=po.total_amount,
        items=items,
    )


@router.post("", response_model=PurchaseOrderRead)
def create_po(payload: PurchaseOrderCreate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    po = create_purchase_order(db, payload)
    db.refresh(po)

    return get_purchase_order(po.id, db)
