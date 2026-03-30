from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.vendor import Vendor
from app.schemas.vendor import VendorCreate, VendorRead
from app.services.auth_service import get_current_user


router = APIRouter(prefix="/api/vendors", tags=["vendors"])


@router.get("", response_model=list[VendorRead])
def list_vendors(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return db.query(Vendor).order_by(Vendor.name.asc()).all()


@router.post("", response_model=VendorRead)
def create_vendor(payload: VendorCreate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    existing = db.query(Vendor).filter(Vendor.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Vendor already exists")

    vendor = Vendor(**payload.model_dump())
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor
