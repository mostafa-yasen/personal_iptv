from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from crud import add_favorite, get_favorites

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def add_to_favorites(item_id: int, db: Session = Depends(get_db)):
    favorite = add_favorite(db, item_id)
    return favorite

@router.get("/")
def list_favorites(db: Session = Depends(get_db)):
    return get_favorites(db)
