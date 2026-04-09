import httpx
from typing import Optional, Dict, List
from urllib.parse import urlparse
from logger import get_logger

logger = get_logger("iptv.xtream")


class XtreamClient:
    """Client for Xtream Codes API"""

    def __init__(self, base_url: str, username: str, password: str):
        # Ensure URL has a protocol
        if not base_url.startswith(('http://', 'https://')):
            base_url = f"http://{base_url}"
        
        parsed = urlparse(base_url)
        self.protocol = parsed.scheme
        self.server = parsed.netloc
        self.username = username
        self.password = password
        self.base_url = f"{self.protocol}://{self.server}"
        
        logger.info(f"XtreamClient initialized - Server: {self.server}, Username: {username}")

    def _build_url(self, action: str, extra_params: dict = None) -> str:
        url = f"{self.base_url}/player_api.php?username={self.username}&password={self.password}&action={action}"
        if extra_params:
            for k, v in extra_params.items():
                url += f"&{k}={v}"
        return url

    async def validate_credentials(self) -> Dict:
        """Validate user credentials and get user info"""
        url = self._build_url("get_user_info")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Validating credentials for {self.username}@{self.server}")
        try:
            async with httpx.AsyncClient(timeout=10, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"Validation response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                logger.debug(f"Validation response data: {data}")
                if data.get("user_info", {}).get("auth") == 1:
                    logger.info(f"Credentials validated successfully for {self.username}")
                    return {"valid": True, "user_info": data.get("user_info", {})}
                logger.warning(f"Invalid credentials for {self.username}")
                return {"valid": False, "error": "Invalid credentials"}
        except Exception as e:
            logger.error(f"Credential validation failed: {str(e)}", exc_info=True)
            return {"valid": False, "error": str(e)}

    async def get_live_streams(self) -> List[Dict]:
        """Get all live TV streams"""
        url = self._build_url("get_live_streams")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching live streams from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"Live streams response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                count = len(data) if isinstance(data, list) else 0
                logger.info(f"Retrieved {count} live streams from {self.server}")
                logger.debug(f"First stream sample: {data[0] if data else 'N/A'}")
                return data
        except Exception as e:
            logger.error(f"Failed to fetch live streams: {str(e)}", exc_info=True)
            return []

    async def get_live_categories(self) -> List[Dict]:
        """Get live TV categories"""
        url = self._build_url("get_live_categories")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching live categories from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"Live categories response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                count = len(data) if isinstance(data, list) else 0
                logger.info(f"Retrieved {count} live categories from {self.server}")
                return data
        except Exception as e:
            logger.error(f"Failed to fetch live categories: {str(e)}", exc_info=True)
            return []

    async def get_vod_streams(self) -> List[Dict]:
        """Get all VOD streams"""
        url = self._build_url("get_vod_streams")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching VOD streams from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"VOD streams response status: {resp.status_code}")
                logger.debug(f"VOD streams response headers: {dict(resp.headers)}")
                resp.raise_for_status()
                data = resp.json()
                count = len(data) if isinstance(data, list) else 0
                logger.info(f"Retrieved {count} VOD streams from {self.server}")
                logger.debug(f"Response data type: {type(data)}")
                if data:
                    logger.debug(f"First VOD stream sample: {data[0]}")
                else:
                    logger.warning(f"Empty VOD response from {self.server}")
                return data
        except Exception as e:
            logger.error(f"Failed to fetch VOD streams: {str(e)}", exc_info=True)
            return []

    async def get_vod_categories(self) -> List[Dict]:
        """Get VOD categories"""
        url = self._build_url("get_vod_categories")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching VOD categories from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"VOD categories response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                count = len(data) if isinstance(data, list) else 0
                logger.info(f"Retrieved {count} VOD categories from {self.server}")
                return data
        except Exception as e:
            logger.error(f"Failed to fetch VOD categories: {str(e)}", exc_info=True)
            return []

    async def get_series(self) -> List[Dict]:
        """Get all series"""
        url = self._build_url("get_series")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching series from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"Series response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                count = len(data) if isinstance(data, list) else 0
                logger.info(f"Retrieved {count} series from {self.server}")
                logger.debug(f"First series sample: {data[0] if data else 'N/A'}")
                return data
        except Exception as e:
            logger.error(f"Failed to fetch series: {str(e)}", exc_info=True)
            return []

    async def get_series_categories(self) -> List[Dict]:
        """Get series categories"""
        url = self._build_url("get_series_categories")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching series categories from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"Series categories response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                count = len(data) if isinstance(data, list) else 0
                logger.info(f"Retrieved {count} series categories from {self.server}")
                return data
        except Exception as e:
            logger.error(f"Failed to fetch series categories: {str(e)}", exc_info=True)
            return []

    async def get_series_info(self, series_id: int) -> Dict:
        """Get detailed info about a series"""
        url = self._build_url("get_series_info", {"series_id": series_id})
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching series info for ID {series_id} from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"Series info response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                logger.info(f"Retrieved series info for ID {series_id}")
                logger.debug(f"Series info data: {data}")
                return data
        except Exception as e:
            logger.error(f"Failed to fetch series info for ID {series_id}: {str(e)}", exc_info=True)
            return {}

    async def get_epg(self, stream_id: int) -> List[Dict]:
        """Get EPG for a stream"""
        url = self._build_url("get_simple_data_table", {"stream_id": stream_id})
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        logger.info(f"Fetching EPG for stream ID {stream_id} from {self.server}")
        try:
            async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
                resp = await client.get(url)
                logger.debug(f"EPG response status: {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                epg_listings = data.get("epg_listings", [])
                count = len(epg_listings)
                logger.info(f"Retrieved {count} EPG listings for stream ID {stream_id}")
                return epg_listings
        except Exception as e:
            logger.error(f"Failed to fetch EPG for stream ID {stream_id}: {str(e)}", exc_info=True)
            return []

    def get_stream_url(self, stream_id: int, stream_type: str = "live", extension: str = "m3u8") -> str:
        """Generate stream URL"""
        if stream_type == "live":
            url = f"{self.base_url}/live/{self.username}/{self.password}/{stream_id}.{extension}"
        elif stream_type == "vod":
            url = f"{self.base_url}/movie/{self.username}/{self.password}/{stream_id}.{extension}"
        elif stream_type == "series":
            url = f"{self.base_url}/series/{self.username}/{self.password}/{stream_id}.{extension}"
        else:
            url = ""
        
        logger.debug(f"Generated stream URL: {url}")
        return url
