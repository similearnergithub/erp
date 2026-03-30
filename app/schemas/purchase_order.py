from decimal import Decimal
from typing import List

from pydantic import BaseModel, Field


class PurchaseOrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class PurchaseOrderItemRead(BaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    line_total: Decimal


class PurchaseOrderCreate(BaseModel):
    reference_no: str = Field(min_length=2, max_length=80)
    vendor_id: int
    status: str = Field(default="Draft", min_length=2, max_length=40)
    items: List[PurchaseOrderItemCreate] = Field(min_length=1)


class PurchaseOrderRead(BaseModel):
    id: int
    reference_no: str
    vendor_id: int
    vendor_name: str
    status: str
    subtotal_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    items: List[PurchaseOrderItemRead]


class PurchaseOrderSummary(BaseModel):
    id: int
    reference_no: str
    vendor_name: str
    status: str
    total_amount: Decimal
