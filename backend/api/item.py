from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from crud import get_items_by_playlist, create_item

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{playlist_id}")
def list_items(playlist_id: int, type: str = None, db: Session = Depends(get_db)):
    return get_items_by_playlist(db, playlist_id, type)

@router.post("/")
def add_item(title: str, type: str, stream_url: str, playlist_id: int, db: Session = Depends(get_db)):
    item = create_item(db, title, type, stream_url, playlist_id)
    return item
