from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from crud import get_playlists, update_playlist_loaded

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def list_playlists(db: Session = Depends(get_db)):
    return get_playlists(db)

@router.post("/reload/{playlist_id}")
def reload_playlist(playlist_id: int, db: Session = Depends(get_db)):
    playlist = update_playlist_loaded(db, playlist_id)
    return {"playlist_id": playlist.id, "last_loaded": playlist.last_loaded}
