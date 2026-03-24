from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

#Snippet Model
class Snippet(Base):
    __tablename__ = "snippets"
    
    #db Column
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text)

    #actual code
    code = Column(Text, nullable=False)
    language = Column(String, nullable=False)
    tags = Column(String)

    #privacy
    is_public = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    #Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    #relationship
    owner = relationship("User", back_populates="snippets")
