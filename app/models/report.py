from sqlalchemy import Column,Integer,ForeignKey,DateTime,JSON,Text
from sqlalchemy.sql import func

from app.database.connection import Base

class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer,primary_key=True,index=True)
    analysis_id = Column(Integer,ForeignKey("analyses.id"),unique=True,nullable=False)
    structured_data = Column(JSON,nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
