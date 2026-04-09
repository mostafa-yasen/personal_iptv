from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from crud import create_playlist, get_playlists, update_playlist, delete_playlist
from iptv.xtream_client import XtreamClient

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/login")
def login_xtream(url: str, username: str, password: str, playlist_name: str, db: Session = Depends(get_db)):
    playlist = create_playlist(db, playlist_name, url, username, password)
    return {"playlist_id": playlist.id, "message": "Playlist created"}


@router.get("/playlists")
def list_playlists(db: Session = Depends(get_db)):
    return get_playlists(db)


from fastapi import Body

@router.put("/playlists/{playlist_id}")
def edit_playlist(playlist_id: int, payload: dict = Body(...), db: Session = Depends(get_db)):
    allowed_keys = {"name", "url", "username", "password"}
    data = {k: payload.get(k) for k in allowed_keys if k in payload}
    playlist = update_playlist(db, playlist_id, **data)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return playlist


@router.delete("/playlists/{playlist_id}")
def remove_playlist(playlist_id: int, db: Session = Depends(get_db)):
    ok = delete_playlist(db, playlist_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return {"deleted": True}


@router.post("/test")
async def test_connection(payload: dict = Body(...)):
    """Test Xtream Codes API connection"""
    url = payload.get("url")
    username = payload.get("username")
    password = payload.get("password")
    
    if not all([url, username, password]):
        return {"connected": False, "error": "Missing credentials"}
    
    try:
        client = XtreamClient(url, username, password)
        result = await client.validate_credentials()
        return {"connected": result.get("valid", False), "info": result}
    except Exception as e:
        return {"connected": False, "error": str(e)}
