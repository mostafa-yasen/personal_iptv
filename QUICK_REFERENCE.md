# IPTV Client - Quick Reference Card

## 🚀 Start Application
```bash
./start.sh
```
Then open: **http://localhost:5173**

---

## 🎯 Quick Test Checklist

### ✅ 1. Backend Health
```bash
curl http://localhost:8000/playlist/
# Expected: {"status":"ok"}
```

### ✅ 2. Stream URL Generation
```bash
cd backend && source .venv/bin/activate
python test_stream_url.py
# Expected: ✅ Stream URL generated successfully
```

### ✅ 3. Frontend Build
```bash
cd frontend && npm run build
# Expected: ✓ built in Xs
```

---

## 🔍 Debug Commands

### View Backend Logs
```bash
# All logs
tail -f backend/logs/xtream.log

# Just stream URLs
tail -f backend/logs/xtream.log | grep "stream URL"

# Errors only
tail -f backend/logs/xtream.log | grep ERROR
```

### View Request Logs
```bash
tail -f backend/logs/requests.log
```

### Test Provider Connection
```bash
curl -X POST http://localhost:8000/auth/test \
  -H "Content-Type: application/json" \
  -d '{"url":"http://provider.com","username":"user","password":"pass"}'
```

### Test Stream URL in VLC
```bash
vlc "http://your-stream-url.m3u8"
```

---

## 🐛 Common Issues - Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| **Backend not starting** | `cd backend && uv sync --all-groups` |
| **Frontend not building** | `cd frontend && npm install` |
| **No streams loading** | Check browser console (F12) |
| **Video won't play** | Check stream URL in VLC |
| **Categories empty** | Provider may not support that content type |
| **Seasons have 0 episodes** | Check backend logs for API response format |

---

## 📱 Browser Console Commands

Open console (F12) and look for:

### ✅ Success Pattern
```
[Playlist] Playing stream - ID: 12345, Type: live
[Player] Fetching stream URL...
[Player] Received stream URL: {url: "..."}
[Player] Using HLS.js for playback
[Player] Video playing
```

### ❌ Error Pattern
```
[Player] Error fetching stream: ...
```

---

## 🎬 Stream URL Format Reference

### Live TV
```
http://<server>/live/<username>/<password>/<stream_id>.m3u8
```

### VOD/Movies
```
http://<server>/movie/<username>/<password>/<stream_id>.m3u8
```

### Series Episodes
```
http://<server>/series/<username>/<password>/<stream_id>.m3u8
```

---

## 📊 API Endpoint Quick Reference

| Endpoint | Purpose |
|----------|---------|
| `GET /playlist/` | Health check |
| `POST /auth/login` | Create playlist |
| `GET /auth/playlists` | List playlists |
| `POST /auth/test` | Test connection |
| `GET /xtream/live/{id}` | Get live channels |
| `GET /xtream/vod/{id}` | Get movies |
| `GET /xtream/series/{id}` | Get series |
| `GET /xtream/series/info/{pid}/{sid}` | Get series details |
| `GET /xtream/stream_url/{pid}/{sid}` | Get stream URL |
| `GET /xtream/epg/{pid}/{sid}` | Get EPG data |

---

## 🎨 UI Navigation Flow

```
Login/Playlists
    ↓
Dashboard (Select Content Type)
    ↓
Playlist Browser (Grid + Categories)
    ↓
Stream Details (Seasons/Episodes) OR Player
    ↓
Player (HLS.js Playback + EPG)
```

---

## 🔧 Configuration Quick Access

| What | Where | Default |
|------|-------|---------|
| Backend port | `backend/main.py` line 47 | 8000 |
| Frontend port | `frontend/vite.config.ts` | 5173 |
| Cache TTL | `frontend/src/utils/cache.ts` line 149 | 5 min |
| Items per page | `frontend/src/pages/Playlist.tsx` line 58 | 20 |
| Log file size | `backend/logger.py` | 10 MB |

---

## 📖 Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Overview & quick start |
| `PLAYBACK_FIX.md` | Playback implementation details |
| `TROUBLESHOOTING.md` | Comprehensive troubleshooting |
| `IMPLEMENTATION_SUMMARY.md` | Complete feature list |
| `QUICK_REFERENCE.md` | This file |

---

## 🎯 Testing URLs

### Local
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Test Stream
```bash
# Live TV
http://localhost:8000/xtream/stream_url/14/1020304?stream_type=live

# VOD
http://localhost:8000/xtream/stream_url/14/236012?stream_type=vod

# Series
http://localhost:8000/xtream/series/info/14/12345
```

---

## 🚨 Emergency Commands

### Kill All Processes
```bash
pkill -f "uvicorn main:app"
pkill -f "vite"
```

### Reset Database
```bash
rm backend/iptv.db
# Then restart: ./start.sh
```

### Clear Browser Cache
```javascript
// In browser console
sessionStorage.clear();
localStorage.clear();
location.reload();
```

### Fresh Install
```bash
# Backend
cd backend
rm -rf .venv
rm -rf __pycache__
python3 -m venv .venv
source .venv/bin/activate
uv sync --all-groups

# Frontend
cd frontend
rm -rf node_modules
rm -rf dist
npm install
npm run build
```

---

## ✅ System Status Check

Run all these to verify system health:

```bash
# 1. Check backend process
ps aux | grep uvicorn

# 2. Check frontend process  
ps aux | grep vite

# 3. Check backend responding
curl http://localhost:8000/playlist/

# 4. Check frontend accessible
curl http://localhost:5173/

# 5. Check logs for errors
tail -20 backend/logs/app.log | grep ERROR

# 6. Check disk space
df -h

# 7. Check network ports
netstat -tuln | grep -E '5173|8000'
```

All checks pass? **System is healthy!** ✅

---

## 🎬 That's It!

You now have everything you need to:
- ✅ Start the application
- ✅ Debug any issues
- ✅ Test stream playback
- ✅ Monitor system health
- ✅ Configure settings
- ✅ Access documentation

**Happy streaming!** 📺
