from sqlalchemy import Column, Integer,String,ForeignKey,DateTime,Text,JSON
from sqlalchemy.sql import func
from app.database.connection import Base

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer,primary_key=True,index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    company_name = Column(String(255),nullable=False)
    company_website = Column(String(500))
    competitor_one = Column(String(255),nullable=False)
    competitor_one_website = Column(String(500))
    competitor_two = Column(String(255),nullable=False)
    competitor_two_website = Column(String(500))
    priorities = Column(JSON,nullable=True)
    recipient_email = Column(String(255),nullable=False)

    status = Column(
        String(30),
        default="queued",
        nullable=False
    )

    error_message = Column(Text,nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
