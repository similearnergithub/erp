from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductRead
from app.services.ai_service import generate_product_description
from app.services.auth_service import get_current_user


router = APIRouter(prefix="/api/products", tags=["products"])


class ProductDescriptionRequest(BaseModel):
    name: str
    category: str


@router.get("", response_model=list[ProductRead])
def list_products(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return db.query(Product).order_by(Product.name.asc()).all()


@router.post("", response_model=ProductRead)
def create_product(payload: ProductCreate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    existing = db.query(Product).filter(Product.sku == payload.sku).first()
    if existing:
        raise HTTPException(status_code=400, detail="SKU already exists")

    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.post("/auto-description")
def auto_description(payload: ProductDescriptionRequest, _=Depends(get_current_user)):
    text = generate_product_description(payload.name, payload.category)
    return {"description": text}
