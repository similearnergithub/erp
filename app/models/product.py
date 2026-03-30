from sqlalchemy import Column, DateTime, Integer, Numeric, String, func
from sqlalchemy.orm import relationship

from app.db.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    sku = Column(String(80), nullable=False, unique=True, index=True)
    category = Column(String(80), nullable=False, default="General")
    unit_price = Column(Numeric(12, 2), nullable=False)
    stock_level = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    po_items = relationship("PurchaseOrderItem", back_populates="product")
