import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/playlist/")
    assert response.status_code == 200


def test_auth_login():
    response = client.post(
        "/auth/login",
        params={
            "url": "http://example.com",
            "username": "user",
            "password": "pass",
            "playlist_name": "TestPlaylist",
        },
    )
    assert response.status_code == 200
    assert "playlist_id" in response.json()
    return response.json()["playlist_id"]


def test_playlist_reload():
    playlist_id = test_auth_login()
    response = client.post(f"/playlist/reload/{playlist_id}")
    assert response.status_code == 200
    assert "last_loaded" in response.json()


def test_add_and_list_item():
    playlist_id = test_auth_login()
    response = client.post(
        "/item/",
        params={
            "title": "Demo Movie",
            "type": "movie",
            "stream_url": "http://stream.url/movie",
            "playlist_id": playlist_id,
        },
    )
    assert response.status_code == 200
    item_id = response.json()["id"]
    response = client.get(f"/item/{playlist_id}?type=movie")
    assert response.status_code == 200
    assert any(item["id"] == item_id for item in response.json())
    return item_id


def test_add_and_list_favorite():
    item_id = test_add_and_list_item()
    response = client.post("/favorite/", params={"item_id": item_id})
    assert response.status_code == 200
    fav_id = response.json()["id"]
    response = client.get("/favorite/")
    assert response.status_code == 200
    assert any(fav["id"] == fav_id for fav in response.json())
