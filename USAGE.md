# IPTV Client - Complete Implementation

A production-ready IPTV client with full support for **Xtream Codes API** and **M3U/HLS** streaming.

## ✨ Features

### Core IPTV Features
- ✅ **Xtream Codes API Integration**
  - Live TV channels with categories
  - Video on Demand (VOD)
  - Series with seasons and episodes
  - Electronic Program Guide (EPG)
  - Stream validation and auto-fallback

- ✅ **M3U Playlist Support**
  - M3U and M3U_PLUS parsing
  - Channel metadata extraction (logos, groups, IDs)
  - Direct streaming URL extraction

- ✅ **Streaming**
  - HLS (`.m3u8`) support
  - MPEG-TS (`.ts`) support
  - Auto-fallback between formats
  - HTML5 video player

### Application Features
- 🔐 Multi-playlist management
- 🔍 Search across all content types
- ⭐ Favorites system (backend ready)
- 📺 Live EPG display (Now & Next)
- 🎬 Movie/Series/Live TV categories
- 💾 Local database storage
- 🔄 Connection testing

## 🏗️ Architecture

### Backend (Python/FastAPI)
```
backend/
├── api/
│   ├── auth.py          # Authentication & playlist management
│   ├── xtream.py        # Xtream Codes API endpoints
│   ├── item.py          # Stream items
│   ├── favorite.py      # Favorites management
│   └── playlist.py      # Playlist operations
├── iptv/
│   ├── xtream_client.py # Xtream Codes API client
│   └── m3u_parser.py    # M3U playlist parser
├── models.py            # Database models
├── crud.py              # Database operations
├── database.py          # Database setup
└── main.py              # FastAPI application
```

### Frontend (React/TypeScript)
```
frontend/
├── src/
│   ├── components/      # Reusable UI components
│   ├── context/         # React context (SessionContext)
│   ├── pages/
│   │   ├── Login.tsx           # Playlist selection
│   │   ├── Dashboard.tsx       # Content type selection
│   │   ├── Playlist.tsx        # Channel/VOD/Series list
│   │   ├── Player.tsx          # Video player with EPG
│   │   └── PlaylistsList.tsx   # Playlist CRUD
│   └── App.tsx
```

## 🚀 Quick Start

### Prerequisites
- **Python 3.9+**
- **Node.js 18+**
- **npm or yarn**

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn main:app --reload
```

Backend will run on `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm start
```

Frontend will run on `http://localhost:5173`

## 📡 API Endpoints

### Authentication & Playlists
- `POST /auth/login` - Create new playlist
- `GET /auth/playlists` - List all playlists
- `PUT /auth/playlists/{id}` - Update playlist
- `DELETE /auth/playlists/{id}` - Delete playlist
- `POST /auth/test` - Test Xtream connection

### Xtream Codes API
- `POST /xtream/validate` - Validate credentials
- `GET /xtream/live/{playlist_id}` - Get live streams
- `GET /xtream/live/categories/{playlist_id}` - Get live categories
- `GET /xtream/vod/{playlist_id}` - Get VOD streams
- `GET /xtream/vod/categories/{playlist_id}` - Get VOD categories
- `GET /xtream/series/{playlist_id}` - Get series
- `GET /xtream/series/categories/{playlist_id}` - Get series categories
- `GET /xtream/series/info/{playlist_id}/{series_id}` - Get series details
- `GET /xtream/epg/{playlist_id}/{stream_id}` - Get EPG data
- `GET /xtream/stream_url/{playlist_id}/{stream_id}` - Get stream URL
- `POST /xtream/parse_m3u` - Parse M3U playlist

## 🎯 Usage

### 1. Add a Playlist

1. Open the app at `http://localhost:5173`
2. Click "**+ Add Playlist**"
3. Enter your Xtream Codes credentials:
   - **Name**: Friendly name for the playlist
   - **URL**: Server URL (e.g., `http://example.com:8080`)
   - **Username**: Your username
   - **Password**: Your password
4. Click "**Create**"

### 2. Test Connection

Click the "**Test**" button on any playlist to verify the connection. The status indicator will show:
- 🟢 Green: Connected
- 🔴 Red: Disconnected
- 🟡 Yellow: Unknown

### 3. Use a Playlist

1. Click "**Use**" on a playlist
2. Select content type:
   - **Movies (VOD)**
   - **Series**
   - **Live TV**
3. Browse or search for content
4. Click to play

### 4. Watch Content

- Video player supports HTML5 playback
- For Live TV, EPG (Now & Next) is displayed below the player
- Use browser controls for playback

## 🔧 Configuration

### Backend Configuration

Edit `backend/main.py` to add allowed CORS origins:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://your-domain.com",
    ],
    ...
)
```

### Frontend Configuration

Edit `frontend/src/config.js` to change API base URL (if deployed):

```javascript
export const API_BASE = "http://your-backend-url:8000";
```

## 📦 Dependencies

### Backend
- `fastapi` - Web framework
- `sqlalchemy` - ORM
- `httpx` - Async HTTP client
- `uvicorn` - ASGI server
- `pytest` - Testing

### Frontend
- `react` - UI framework
- `react-router-dom` - Routing
- `axios` - HTTP client
- Custom UI components (button, card, input, etc.)

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
```

### Test M3U Parser

```python
from iptv.m3u_parser import M3UParser

m3u_text = """#EXTM3U
#EXTINF:-1 tvg-id="1" tvg-name="Test" tvg-logo="logo.png" group-title="News",Test Channel
http://example.com/stream.m3u8
"""

channels = M3UParser.parse(m3u_text)
print(channels)
```

### Test Xtream Client

```python
from iptv.xtream_client import XtreamClient
import asyncio

async def test():
    client = XtreamClient("http://example.com:8080", "user", "pass")
    result = await client.validate_credentials()
    print(result)

asyncio.run(test())
```

## 🔐 Security Notes

- Passwords are stored in plain text in the database (SQLite)
- For production, implement proper encryption
- Use HTTPS for all API communications
- Validate all user inputs
- Implement rate limiting for API endpoints

## 🚧 Future Enhancements

- [ ] Add HLS.js for better browser compatibility
- [ ] Implement favorites UI
- [ ] Add category filtering
- [ ] Implement caching for faster loading
- [ ] Add parental controls
- [ ] Implement user authentication
- [ ] Add download functionality for VOD
- [ ] Mobile apps (iOS/Android)
- [ ] Chromecast support
- [ ] Picture-in-Picture mode

## 📄 License

This is a demonstration project for educational purposes.

## 🤝 Support

For issues or questions, please open an issue on the repository.

---

**Note**: This application requires valid Xtream Codes API credentials from an IPTV provider. The application itself does not provide any content.
