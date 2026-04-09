from api import auth, playlist, item, favorite, xtream
from database import Base, engine
from middleware import LoggingMiddleware
from logger import get_logger

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

logger = get_logger("iptv.app")

app = FastAPI(
    title="IPTV Backend",
    description="Backend for IPTV Player with Xtream Codes API support",
    version="1.0.0",
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables if they do not exist
logger.info("Initializing database tables...")
Base.metadata.create_all(bind=engine)
logger.info("Database tables initialized successfully")

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(playlist.router, prefix="/playlist", tags=["Playlist"])
app.include_router(item.router, prefix="/item", tags=["Items"])
app.include_router(favorite.router, prefix="/favorite", tags=["Favorites"])
app.include_router(xtream.router, prefix="/xtream", tags=["Xtream Codes API"])

logger.info("IPTV Backend started successfully")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="localhost", port=8000)
