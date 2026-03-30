from pydantic import BaseModel, Field


class VendorBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    contact: str = Field(min_length=3, max_length=120)
    rating: float = Field(ge=0, le=5)


class VendorCreate(VendorBase):
    pass


class VendorRead(VendorBase):
    id: int

    model_config = {"from_attributes": True}
