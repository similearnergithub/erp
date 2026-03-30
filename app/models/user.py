from sqlalchemy import Column, DateTime, Integer, String, func

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    oauth_provider = Column(String(40), nullable=False, default="github")
    oauth_sub = Column(String(150), nullable=False, unique=True, index=True)
    email = Column(String(150), nullable=False, unique=True, index=True)
    full_name = Column(String(150), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
