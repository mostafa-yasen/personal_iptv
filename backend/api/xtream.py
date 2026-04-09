from fastapi import APIRouter, Depends, HTTPException, Body, Request
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Playlist
from iptv.xtream_client import XtreamClient
from iptv.m3u_parser import M3UParser
from typing import Optional
from logger import get_logger
import httpx

logger = get_logger("iptv.xtream")
router = APIRouter()

# Global HTTP client for persistent connections (helps with session validation)
http_client_pool = {}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/validate")
async def validate_xtream_credentials(payload: dict = Body(...)):
    """Validate Xtream Codes credentials"""
    url = payload.get("url")
    username = payload.get("username")
    password = payload.get("password")
    
    logger.info(f"Validating Xtream credentials for {username}@{url}")

    if not all([url, username, password]):
        logger.warning("Missing required fields for credential validation")
        raise HTTPException(status_code=400, detail="Missing required fields")

    client = XtreamClient(url, username, password)
    result = await client.validate_credentials()
    
    logger.info(f"Validation result for {username}@{url}: {result.get('valid', False)}")
    return result


@router.get("/live/{playlist_id}")
async def get_live_streams(playlist_id: int, db: Session = Depends(get_db)):
    """Get live TV streams for a playlist"""
    logger.info(f"Fetching live streams for playlist ID: {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    logger.debug(f"Playlist details: {playlist.name} - {playlist.url}")
    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    streams = await client.get_live_streams()
    logger.info(f"Returning {len(streams)} live streams for playlist ID {playlist_id}")
    return streams


@router.get("/live/categories/{playlist_id}")
async def get_live_categories(playlist_id: int, db: Session = Depends(get_db)):
    """Get live TV categories"""
    logger.info(f"Fetching live categories for playlist ID: {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    categories = await client.get_live_categories()
    logger.info(f"Returning {len(categories)} live categories for playlist ID {playlist_id}")
    return categories


@router.get("/vod/{playlist_id}")
async def get_vod_streams(playlist_id: int, db: Session = Depends(get_db)):
    """Get VOD streams for a playlist"""
    logger.info(f"Fetching VOD streams for playlist ID: {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    logger.debug(f"Playlist details: {playlist.name} - {playlist.url}")
    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    streams = await client.get_vod_streams()
    logger.info(f"Returning {len(streams)} VOD streams for playlist ID {playlist_id}")
    return streams


@router.get("/vod/categories/{playlist_id}")
async def get_vod_categories(playlist_id: int, db: Session = Depends(get_db)):
    """Get VOD categories"""
    logger.info(f"Fetching VOD categories for playlist ID: {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    categories = await client.get_vod_categories()
    logger.info(f"Returning {len(categories)} VOD categories for playlist ID {playlist_id}")
    return categories


@router.get("/series/{playlist_id}")
async def get_series(playlist_id: int, db: Session = Depends(get_db)):
    """Get series for a playlist"""
    logger.info(f"Fetching series for playlist ID: {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    logger.debug(f"Playlist details: {playlist.name} - {playlist.url}")
    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    series = await client.get_series()
    logger.info(f"Returning {len(series)} series for playlist ID {playlist_id}")
    return series


@router.get("/series/categories/{playlist_id}")
async def get_series_categories(playlist_id: int, db: Session = Depends(get_db)):
    """Get series categories"""
    logger.info(f"Fetching series categories for playlist ID: {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    categories = await client.get_series_categories()
    logger.info(f"Returning {len(categories)} series categories for playlist ID {playlist_id}")
    return categories


@router.get("/series/info/{playlist_id}/{series_id}")
async def get_series_info(playlist_id: int, series_id: int, db: Session = Depends(get_db)):
    """Get detailed series information"""
    logger.info(f"Fetching series info for series ID {series_id} in playlist ID {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    info = await client.get_series_info(series_id)
    logger.info(f"Returning series info for series ID {series_id}")
    return info


@router.get("/epg/{playlist_id}/{stream_id}")
async def get_epg(playlist_id: int, stream_id: int, db: Session = Depends(get_db)):
    """Get EPG for a stream"""
    logger.info(f"Fetching EPG for stream ID {stream_id} in playlist ID {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    epg = await client.get_epg(stream_id)
    logger.info(f"Returning {len(epg)} EPG entries for stream ID {stream_id}")
    return epg


@router.get("/stream_url/{playlist_id}/{stream_id}")
async def get_stream_url(
    playlist_id: int,
    stream_id: int,
    stream_type: str = "live",
    extension: str = "m3u8",
    db: Session = Depends(get_db)
):
    """Get stream URL for playback"""
    logger.info(f"Generating stream URL for stream ID {stream_id} (type: {stream_type}) in playlist ID {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    # IPTV server doesn't return CORS headers, so we use a CORS proxy
    # The CORS proxy will also rewrite m3u8 playlists to route segments through it
    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    direct_url = client.get_stream_url(stream_id, stream_type, extension)
    
    # Attempt to return direct URL when it's safe for browser playback
    try:
        async_client = httpx.AsyncClient(timeout=10, follow_redirects=True)
        head_resp = await async_client.head(direct_url, headers={"User-Agent": "Mozilla/5.0"})
        await async_client.aclose()

        content_type = head_resp.headers.get("content-type", "")
        acao = head_resp.headers.get("access-control-allow-origin")

        # If provider allows CORS or the resource is directly accessible and not blocked, return direct URL
        if head_resp.status_code == 200 and (acao == "*" or acao is not None):
            logger.info(f"Direct URL appears CORS-friendly, returning direct URL for stream {stream_id}")
            return {"url": direct_url, "direct": True}
    except Exception as e:
        logger.debug(f"Direct URL HEAD check failed or not CORS-friendly: {e}")

    # Fallback to CORS proxy wrapping
    import base64
    encoded_url = base64.urlsafe_b64encode(direct_url.encode('utf-8')).decode('ascii')
    proxied_url = f"http://localhost:8000/xtream/cors-proxy?url={encoded_url}"
    
    logger.info(f"Generated CORS-proxied URL for stream ID {stream_id} (type: {stream_type})")
    logger.debug(f"Direct URL: {direct_url}")
    logger.debug(f"Proxied URL: {proxied_url}")
    
    return {"url": proxied_url, "direct": False}


@router.get("/proxy/{playlist_id}/{stream_id}")
async def proxy_stream(
    request: Request,
    playlist_id: int,
    stream_id: int,
    stream_type: str = "live",
    extension: str = "m3u8",
    segment: str = None,
    segment_url: str = None,
    db: Session = Depends(get_db)
):
    """Proxy stream with proper headers and persistent connections to bypass CORS/403/409 issues"""
    from fastapi.responses import StreamingResponse, Response
    
    logger.info(f"Proxying stream ID {stream_id} (type: {stream_type}) in playlist ID {playlist_id}, segment_url: {segment_url}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    stream_url = client.get_stream_url(stream_id, stream_type, extension)
    
    # Get or create persistent HTTP client for this playlist
    client_key = f"{playlist_id}"
    if client_key not in http_client_pool:
        http_client_pool[client_key] = httpx.AsyncClient(
            timeout=30,
            follow_redirects=True,
            limits=httpx.Limits(max_keepalive_connections=10, max_connections=20)
        )
    
    http_client = http_client_pool[client_key]
    
    # Parse server URL properly
    server_parts = playlist.url.split('/')
    server_host = server_parts[0] if server_parts else playlist.url
    
    # Build headers that mimic a real browser request
    # CRITICAL: Don't set Origin header - let it be implicit or absent
    # Many CDNs reject requests with Origin: null
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate",
        "Referer": f"http://{server_host}/"
    }
    
    # Forward client IP if available (helps with some session validation)
    if request.client:
        headers["X-Forwarded-For"] = request.client.host
    
    import base64
    if segment_url:
        # Proxy a segment or sub-playlist file using the full original URL
        try:
            decoded_url = base64.urlsafe_b64decode(segment_url.encode('ascii')).decode('utf-8')
            import urllib.parse
            if not decoded_url.startswith('http'):
                segment_url_full = urllib.parse.urljoin(stream_url, decoded_url)
            else:
                segment_url_full = decoded_url
            
            logger.info(f"Proxying segment: {segment_url_full}")
            
            # Use streaming response to avoid buffering large video segments
            async def stream_segment():
                async with http_client.stream("GET", segment_url_full, headers=headers) as response:
                    if response.status_code != 200:
                        logger.error(f"Segment request failed: {response.status_code}")
                        yield b""
                        return
                    async for chunk in response.aiter_bytes(chunk_size=65536):
                        yield chunk
            
            return StreamingResponse(
                stream_segment(),
                media_type="video/mp2t",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET, OPTIONS",
                    "Access-Control-Allow-Headers": "*",
                    "Cache-Control": "no-cache"
                }
            )
        except Exception as e:
            logger.error(f"Failed to proxy segment: {str(e)}")
            raise HTTPException(status_code=502, detail=f"Failed to proxy segment: {str(e)}")
    elif segment:
        # Legacy fallback for old ?segment= usage
        import urllib.parse
        segment_url_full = f"{stream_url.rsplit('/', 1)[0]}/{urllib.parse.unquote(segment)}"
        logger.info(f"Proxying segment (legacy): {segment_url_full}")
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as http_client:
                segment_response = await http_client.get(segment_url_full, headers=headers)
                segment_response.raise_for_status()
                return StreamingResponse(
                    segment_response.aiter_bytes(),
                    media_type=segment_response.headers.get("content-type", "application/octet-stream"),
                    headers={
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Methods": "GET, OPTIONS",
                        "Access-Control-Allow-Headers": "*",
                    }
                )
        except Exception as e:
            logger.error(f"Failed to proxy segment (legacy): {str(e)}")
            raise HTTPException(status_code=502, detail=f"Failed to proxy segment: {str(e)}")
    else:
        # Proxy the main playlist
        logger.info(f"Proxying playlist from: {stream_url}")
        try:
            response = await http_client.get(stream_url, headers=headers)
            response.raise_for_status()
            
            content_type = response.headers.get("content-type", "application/vnd.apple.mpegurl")
            content = response.content
            
            # If it's an m3u8 playlist, rewrite the URLs to go through proxy
            if "mpegurl" in content_type or extension == "m3u8":
                try:
                    text = content.decode('utf-8')
                    lines = text.split('\n')
                    modified_lines = []
                    import base64
                    for line in lines:
                        if line and not line.startswith('#'):
                            # Encode the full original URL (relative or absolute)
                            segment_url_b64 = base64.urlsafe_b64encode(line.encode('utf-8')).decode('ascii')
                            proxied_url = f"/xtream/proxy/{playlist_id}/{stream_id}?stream_type={stream_type}&extension={extension}&segment_url={segment_url_b64}"
                            modified_lines.append(proxied_url)
                        else:
                            modified_lines.append(line)
                    content = '\n'.join(modified_lines).encode('utf-8')
                    logger.debug(f"Rewrote {len([l for l in lines if l and not l.startswith('#')])} URLs in playlist")
                except Exception as e:
                    logger.warning(f"Failed to rewrite URLs in playlist: {e}")
            
            return Response(
                content=content,
                media_type=content_type,
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET, OPTIONS",
                    "Access-Control-Allow-Headers": "*",
                    "Cache-Control": "no-cache"
                }
            )
        except Exception as e:
            logger.error(f"Failed to proxy playlist: {str(e)}")
            raise HTTPException(status_code=502, detail=f"Failed to proxy playlist: {str(e)}")


@router.get("/cors-proxy")
async def cors_proxy(url: str):
    """
    CORS proxy for m3u8 playlists ONLY
    Segments are returned as direct URLs (they have session tokens and work directly)
    Usage: /xtream/cors-proxy?url=<base64_encoded_url>
    """
    from fastapi.responses import Response
    import base64
    import urllib.parse
    
    try:
        # Decode the URL
        decoded_url = base64.urlsafe_b64decode(url.encode('ascii')).decode('utf-8')
        logger.info(f"CORS proxy forwarding: {decoded_url}")
        
        # Get or create HTTP client
        if "cors_proxy_client" not in http_client_pool:
            http_client_pool["cors_proxy_client"] = httpx.AsyncClient(
                timeout=60,
                follow_redirects=True,
                limits=httpx.Limits(max_keepalive_connections=50, max_connections=100)
            )
        
        client = http_client_pool["cors_proxy_client"]
        
        # Simple headers - no Origin to avoid triggering CDN blocks
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "*/*"
        }
        
        response = await client.get(decoded_url, headers=headers)
        response.raise_for_status()
        
        content_type = response.headers.get("content-type", "application/octet-stream")
        
        # Only handle m3u8 playlists - rewrite to use direct segment URLs
        if "mpegurl" in content_type or decoded_url.endswith(".m3u8"):
            try:
                text = response.content.decode('utf-8')
                lines = text.split('\n')
                modified_lines = []
                
                for line in lines:
                    if line and not line.startswith('#'):
                        # This is a segment or sub-playlist URL
                        # Resolve relative URLs to absolute URLs (direct)
                        if not line.startswith('http'):
                            segment_url = urllib.parse.urljoin(decoded_url, line)
                        else:
                            segment_url = line
                        
                        # Return proxied segment URLs that go through our /xtream/segment endpoint
                        # Sub-playlists (.m3u8) should remain proxied through cors-proxy
                        if segment_url.endswith('.m3u8'):
                            encoded_segment = base64.urlsafe_b64encode(segment_url.encode('utf-8')).decode('ascii')
                            proxied_segment = f"/xtream/cors-proxy?url={encoded_segment}"
                            modified_lines.append(proxied_segment)
                        else:
                            import base64
                            encoded_segment = base64.urlsafe_b64encode(segment_url.encode('utf-8')).decode('ascii')
                            encoded_playlist = base64.urlsafe_b64encode(decoded_url.encode('utf-8')).decode('ascii')
                            proxied_segment = f"/xtream/proxy-segment?url={encoded_segment}&playlist={encoded_playlist}"
                            modified_lines.append(proxied_segment)
                    else:
                        modified_lines.append(line)
                
                content = '\n'.join(modified_lines).encode('utf-8')
                logger.debug(f"Rewrote {len([l for l in lines if l and not l.startswith('#')])} URLs in m3u8 playlist (sub-playlists proxied, segments proxied)")
                
                return Response(
                    content=content,
                    media_type="application/vnd.apple.mpegurl",
                    headers={
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
                        "Access-Control-Allow-Headers": "*",
                        "Access-Control-Expose-Headers": "Content-Length, Content-Range",
                        "Cache-Control": "no-cache"
                    }
                )
            except Exception as e:
                logger.warning(f"Failed to rewrite m3u8 playlist: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to process playlist: {str(e)}")
        else:
            # This shouldn't happen - we should only proxy m3u8 files
            logger.error(f"CORS proxy received non-m3u8 request: {decoded_url}")
            raise HTTPException(status_code=400, detail="CORS proxy only handles m3u8 playlists")
            
    except Exception as e:
        logger.error(f"CORS proxy error: {str(e)}")
        raise HTTPException(status_code=502, detail=f"Proxy error: {str(e)}")


@router.get("/direct_url/{playlist_id}/{stream_id}")


@router.get("/segment")
async def proxy_segment(url: str, playlist: str = None, request: Request = None, db: Session = Depends(get_db)):
    """Proxy individual media segments (.ts, .aac, etc.) through the backend so we can set headers/CORS.
    Usage: /xtream/segment?url=<base64_encoded_url>&playlist=<base64_playlist_url>
    """
    from fastapi.responses import StreamingResponse
    import base64, urllib.parse

    try:
        decoded_url = base64.urlsafe_b64decode(url.encode('ascii')).decode('utf-8')
        decoded_playlist = None
        if playlist:
            try:
                decoded_playlist = base64.urlsafe_b64decode(playlist.encode('ascii')).decode('utf-8')
            except Exception:
                decoded_playlist = None

        logger.info(f"Proxying media segment: {decoded_url} (playlist: {decoded_playlist})")

        # Prefer using cors_proxy_client to preserve session/state if available
        client = None
        if "cors_proxy_client" in http_client_pool:
            client = http_client_pool["cors_proxy_client"]
        else:
            if "segment_client" not in http_client_pool:
                http_client_pool["segment_client"] = httpx.AsyncClient(
                    timeout=30,
                    follow_redirects=True,
                    limits=httpx.Limits(max_keepalive_connections=20, max_connections=50)
                )
            client = http_client_pool["segment_client"]

        # Build headers; use the full playlist URL as Referer when available
        parsed_seg = urllib.parse.urlparse(decoded_url)
        referer = decoded_playlist if decoded_playlist else f"{parsed_seg.scheme}://{parsed_seg.netloc}/"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": referer,
            "Connection": "keep-alive",
            "Accept-Encoding": "gzip, deflate, br",
        }
        if request and request.client:
            headers["X-Forwarded-For"] = request.client.host

        async def stream_resp():
            # Attempt sequence of fetches with diagnostics & retries
            attempt = 1
            async with client.stream("GET", decoded_url, headers=headers) as resp:
                if resp.status_code == 200:
                    async for chunk in resp.aiter_bytes(chunk_size=65536):
                        yield chunk
                    return
                body_preview = await resp.aread()
                logger.warning(f"Attempt {attempt}: initial fetch failed: status={resp.status_code} headers={dict(resp.headers)} body_preview={body_preview[:300]}")

            # Attempt 2: retry with Origin header = playlist origin and Connection: close
            attempt += 1
            retry_headers = headers.copy()
            if decoded_playlist:
                pl_parsed = urllib.parse.urlparse(decoded_playlist)
                retry_headers["Origin"] = f"{pl_parsed.scheme}://{pl_parsed.netloc}"
            retry_headers["Connection"] = "close"
            async with client.stream("GET", decoded_url, headers=retry_headers) as resp2:
                if resp2.status_code == 200:
                    async for chunk in resp2.aiter_bytes(chunk_size=65536):
                        yield chunk
                    return
                body_preview2 = await resp2.aread()
                logger.warning(f"Attempt {attempt}: origin retry failed: status={resp2.status_code} headers={dict(resp2.headers)} body_preview={body_preview2[:300]}")

            # Attempt 3: include cookies from client (if any)
            attempt += 1
            try:
                ck_header = None
                # Extract cookies from client's cookie_jar if present
                if hasattr(client, 'cookies') and client.cookies:
                    cookies = client.cookies.jar if hasattr(client.cookies, 'jar') else client.cookies
                    # Build Cookie header string
                    cookie_pairs = []
                    for cookie in cookies:
                        cookie_pairs.append(f"{cookie.name}={cookie.value}")
                    ck_header = '; '.join(cookie_pairs)
                headers_with_cookies = retry_headers.copy()
                if ck_header:
                    headers_with_cookies['Cookie'] = ck_header
                async with client.stream("GET", decoded_url, headers=headers_with_cookies) as resp3:
                    if resp3.status_code == 200:
                        async for chunk in resp3.aiter_bytes(chunk_size=65536):
                            yield chunk
                        return
                    body_preview3 = await resp3.aread()
                    logger.warning(f"Attempt {attempt}: cookies retry failed: status={resp3.status_code} headers={dict(resp3.headers)} body_preview={body_preview3[:300]}")
            except Exception as e:
                logger.exception(f"Attempt {attempt}: cookies retry encountered exception: {e}")

            # Attempt 4: replay playlist retrieval immediately before fetching the segment to re-establish session state
            attempt += 1
            try:
                if decoded_playlist:
                    logger.info(f"Attempt {attempt}: replaying playlist fetch to re-establish session before segment fetch")
                    # Use cors_proxy_client if present, else create temp client
                    replay_client = http_client_pool.get('cors_proxy_client') or httpx.AsyncClient(timeout=15, follow_redirects=True)
                    replay_headers = {"User-Agent": headers.get('User-Agent'), "Accept": "*/*"}
                    await replay_client.get(decoded_playlist, headers=replay_headers)
                    # Now try fetching segment once more
                    async with replay_client.stream("GET", decoded_url, headers=headers) as resp4:
                        if resp4.status_code == 200:
                            async for chunk in resp4.aiter_bytes(chunk_size=65536):
                                yield chunk
                            return
                        body_preview4 = await resp4.aread()
                        logger.error(f"Attempt {attempt}: replay fetch failed: status={resp4.status_code} headers={dict(resp4.headers)} body_preview={body_preview4[:300]}")
                    # If replay_client was temporary, close it
                    if replay_client is not http_client_pool.get('cors_proxy_client'):
                        await replay_client.aclose()
            except Exception as e:
                logger.exception(f"Attempt {attempt}: replay attempt encountered exception: {e}")

            # All attempts failed - yield empty and log final diagnostics
            logger.error(f"All segment fetch attempts failed for {decoded_url}")
            yield b""

        return StreamingResponse(
            stream_resp(),
            media_type="video/mp2t",
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "Cache-Control": "no-cache"
            }
        )

    except Exception as e:
        logger.error(f"Failed to proxy segment: {e}")
        raise HTTPException(status_code=502, detail=f"Failed to proxy segment: {str(e)}")


@router.get("/proxy-segment")
async def proxy_segment_server_bound(url: str, playlist: str = None, request: Request = None, db: Session = Depends(get_db)):
    """Server-bound proxy for segments that always uses the cors_proxy_client (shared session) to ensure provider session continuity."""
    from fastapi.responses import StreamingResponse
    import base64, urllib.parse

    try:
        decoded_url = base64.urlsafe_b64decode(url.encode('ascii')).decode('utf-8')
        decoded_playlist = None
        if playlist:
            try:
                decoded_playlist = base64.urlsafe_b64decode(playlist.encode('ascii')).decode('utf-8')
            except Exception:
                decoded_playlist = None

        logger.info(f"Proxying (server-bound) media segment: {decoded_url} (playlist: {decoded_playlist})")

        # Must use cors_proxy_client to preserve the same session/cookies/connection as the playlist fetch
        if "cors_proxy_client" not in http_client_pool:
            http_client_pool["cors_proxy_client"] = httpx.AsyncClient(
                timeout=60,
                follow_redirects=True,
                limits=httpx.Limits(max_keepalive_connections=50, max_connections=100)
            )
        client = http_client_pool["cors_proxy_client"]

        # Build headers using playlist as Referer when available
        parsed_seg = urllib.parse.urlparse(decoded_url)
        referer = decoded_playlist if decoded_playlist else f"{parsed_seg.scheme}://{parsed_seg.netloc}/"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": referer,
            "Connection": "keep-alive",
            "Accept-Encoding": "gzip, deflate, br",
        }
        if request and request.client:
            headers["X-Forwarded-For"] = request.client.host

        async def stream_resp():
            async with client.stream("GET", decoded_url, headers=headers) as resp:
                if resp.status_code != 200:
                    body_preview = await resp.aread()
                    logger.error(f"Server-bound segment fetch failed: {resp.status_code} headers={dict(resp.headers)} body_preview={body_preview[:200]}")
                    yield b""
                    return
                async for chunk in resp.aiter_bytes(chunk_size=65536):
                    yield chunk

        return StreamingResponse(
            stream_resp(),
            media_type="video/mp2t",
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "Cache-Control": "no-cache"
            }
        )

    except Exception as e:
        logger.error(f"Failed to proxy segment (server-bound): {e}")
        raise HTTPException(status_code=502, detail=f"Failed to proxy segment: {str(e)}")


@router.get("/direct_url/{playlist_id}/{stream_id}")
async def get_direct_stream_url(
    playlist_id: int,
    stream_id: int,
    stream_type: str = "live",
    extension: str = "m3u8",
    db: Session = Depends(get_db)
):
    """Get direct stream URL that uses CORS proxy for m3u8 playlists"""
    logger.info(f"Generating direct URL for stream ID {stream_id} (type: {stream_type}) in playlist ID {playlist_id}")
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    if not playlist:
        logger.error(f"Playlist ID {playlist_id} not found")
        raise HTTPException(status_code=404, detail="Playlist not found")

    client = XtreamClient(playlist.url, playlist.username, playlist.password)
    direct_url = client.get_stream_url(stream_id, stream_type, extension)
    
    # For m3u8 playlists, attempt to return direct URL if CORS-friendly, else proxy
    if extension == "m3u8":
        try:
            async_client = httpx.AsyncClient(timeout=10, follow_redirects=True)
            head_resp = await async_client.head(direct_url, headers={"User-Agent": "Mozilla/5.0"})
            await async_client.aclose()

            acao = head_resp.headers.get("access-control-allow-origin")
            if head_resp.status_code == 200 and (acao == "*" or acao is not None):
                logger.info(f"Direct m3u8 URL seems accessible with CORS, returning direct_url for stream {stream_id}")
                return {"url": direct_url, "direct": True}
        except Exception as e:
            logger.debug(f"Direct URL check failed: {e}")

        import base64
        encoded_url = base64.urlsafe_b64encode(direct_url.encode('utf-8')).decode('ascii')
        proxied_url = f"http://localhost:8000/xtream/cors-proxy?url={encoded_url}"
        logger.info(f"Wrapped m3u8 URL in CORS proxy: {proxied_url}")
        return {"url": proxied_url, "direct": False}
    else:
        # Direct URLs for video files (no CORS issues typically)
        logger.info(f"Returning direct URL: {direct_url}")
        return {"url": direct_url, "direct": True}



async def parse_m3u(payload: dict = Body(...)):
    """Parse M3U playlist"""
    logger.info("Parsing M3U playlist")
    m3u_text = payload.get("m3u_text")
    if not m3u_text:
        logger.warning("No M3U text provided")
        raise HTTPException(status_code=400, detail="No M3U text provided")

    try:
        channels = M3UParser.parse(m3u_text)
        logger.info(f"Successfully parsed M3U playlist: {len(channels)} channels found")
        return {"channels": channels, "count": len(channels)}
    except Exception as e:
        logger.error(f"Failed to parse M3U playlist: {str(e)}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))
