from sqlalchemy.orm import Session
from models import Playlist, Item, Favorite
import datetime


def create_playlist(db: Session, name: str, url: str, username: str, password: str):
    playlist = Playlist(name=name, url=url, username=username, password=password)
    db.add(playlist)
    db.commit()
    db.refresh(playlist)
    return playlist


def get_playlists(db: Session):
    return db.query(Playlist).all()


def update_playlist_loaded(db: Session, playlist_id: int):
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if playlist:
        playlist.last_loaded = datetime.datetime.now(datetime.timezone.utc)
        db.commit()
        db.refresh(playlist)
    return playlist


def update_playlist(db: Session, playlist_id: int, name: str = None, url: str = None, username: str = None, password: str = None):
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        return None
    if name is not None:
        playlist.name = name
    if url is not None:
        playlist.url = url
    if username is not None:
        playlist.username = username
    if password is not None:
        playlist.password = password
    db.commit()
    db.refresh(playlist)
    return playlist


def delete_playlist(db: Session, playlist_id: int):
    # Delete items belonging to the playlist first to avoid FK constraint errors
    db.query(Item).filter(Item.playlist_id == playlist_id).delete()
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        return False
    db.delete(playlist)
    db.commit()
    return True


def create_item(db: Session, title: str, type_: str, stream_url: str, playlist_id: int):
    item = Item(title=title, type=type_, stream_url=stream_url, playlist_id=playlist_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def get_items_by_playlist(db: Session, playlist_id: int, type_: str = None):
    query = db.query(Item).filter(Item.playlist_id == playlist_id)
    if type_:
        query = query.filter(Item.type == type_)
    return query.all()


def add_favorite(db: Session, item_id: int):
    favorite = Favorite(item_id=item_id)
    db.add(favorite)
    db.commit()
    db.refresh(favorite)
    return favorite


def get_favorites(db: Session):
    return db.query(Favorite).all()
