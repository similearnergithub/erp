from decimal import Decimal

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    sku: str = Field(min_length=2, max_length=80)
    category: str = Field(min_length=2, max_length=80)
    unit_price: Decimal = Field(gt=0)
    stock_level: int = Field(ge=0)


class ProductCreate(ProductBase):
    pass


class ProductRead(ProductBase):
    id: int

    model_config = {"from_attributes": True}
