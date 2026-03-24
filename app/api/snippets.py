from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.snippet import Snippet
from app.schemas.snippet import SnippetCreate, SnippetUpdate, SnippetResponse

router = APIRouter(prefix="/snippets", tags=["Snippets"])

#Snippet create route
@router.post("/", response_model=SnippetResponse, status_code=status.HTTP_201_CREATED)
def create_snippet(
    snippet_data: SnippetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_snippet = Snippet(
        **snippet_data.model_dump(),
        owner_id=current_user.id
    )
    
    db.add(new_snippet)
    db.commit()
    db.refresh(new_snippet)
    
    return new_snippet


@router.get("/", response_model=List[SnippetResponse])
def get_snippets(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    language: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Snippet).filter(Snippet.owner_id == current_user.id)
    
    if language:
        query = query.filter(Snippet.language == language)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Snippet.title.ilike(search_filter)) | 
            (Snippet.description.ilike(search_filter))
        )
    
    snippets = query.offset(skip).limit(limit).all()
    return snippets


#publish public snippet route
@router.get("/public", response_model=List[SnippetResponse])
def get_public_snippets(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    language: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Snippet).filter(Snippet.is_public == True)
    
    if language:
        query = query.filter(Snippet.language == language)
    
    snippets = query.offset(skip).limit(limit).all()
    return snippets


#get public snippets route
@router.get("/{snippet_id}", response_model=SnippetResponse)
def get_snippet(
    snippet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    
    if not snippet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Snippet not found"
        )
    
    if snippet.owner_id != current_user.id and not snippet.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this snippet"
        )
    
    return snippet


#update snippet 
@router.put("/{snippet_id}", response_model=SnippetResponse)
def update_snippet(
    snippet_id: int,
    snippet_data: SnippetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    
    if not snippet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Snippet not found"
        )
    
    if snippet.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this snippet"
        )
    
    update_data = snippet_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(snippet, field, value)
    
    db.commit()
    db.refresh(snippet)
    
    return snippet

#delete snippet route
@router.delete("/{snippet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_snippet(
    snippet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    
    if not snippet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Snippet not found"
        )
    
    if snippet.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this snippet"
        )
    
    db.delete(snippet)
    db.commit()
    
    return None
