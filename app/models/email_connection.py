from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Boolean,
    Text
)
from sqlalchemy.sql import func
from app.database.connection import Base


class EmailConnection(Base):
    __tablename__ = "email_connections"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    provider = Column(String(30), default="google", nullable=False)

    email_address = Column(String(255), nullable=False)

    encrypted_access_token = Column(Text, nullable=True)

    encrypted_refresh_token = Column(Text, nullable=True)

    is_active = Column(Boolean, default=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
