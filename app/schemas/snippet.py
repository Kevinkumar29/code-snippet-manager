from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SnippetBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    code: str = Field(..., min_length=1)
    language: str = Field(..., min_length=1)
    tags: Optional[str] = None
    is_public: bool = False


class SnippetCreate(SnippetBase):
    pass


class SnippetUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    code: Optional[str] = Field(None, min_length=1)
    language: Optional[str] = Field(None, min_length=1)
    tags: Optional[str] = None
    is_public: Optional[bool] = None


class SnippetResponse(SnippetBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
