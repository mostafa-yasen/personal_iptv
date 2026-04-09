import re
from typing import List, Dict


class M3UParser:
    """Parser for M3U and M3U_PLUS playlists"""

    @staticmethod
    def parse(m3u_text: str) -> List[Dict]:
        """Parse M3U playlist text into structured channel list"""
        if not m3u_text.startswith("#EXTM3U"):
            raise ValueError("Invalid M3U playlist")

        channels = []
        lines = m3u_text.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            if line.startswith("#EXTINF:"):
                # Parse EXTINF line
                info_line = line[8:]  # Remove #EXTINF:
                
                # Extract attributes
                attrs = {}
                for match in re.finditer(r'(\w+(?:-\w+)*)="([^"]*)"', info_line):
                    attrs[match.group(1)] = match.group(2)

                # Extract channel name (after last comma)
                name_match = re.search(r',(.*)$', info_line)
                name = name_match.group(1).strip() if name_match else "Unknown"

                # Get URL from next non-empty line
                url = ""
                i += 1
                while i < len(lines):
                    url_line = lines[i].strip()
                    if url_line and not url_line.startswith("#"):
                        url = url_line
                        break
                    i += 1

                channel = {
                    "name": name,
                    "url": url,
                    "tvg_id": attrs.get("tvg-id", ""),
                    "tvg_name": attrs.get("tvg-name", ""),
                    "tvg_logo": attrs.get("tvg-logo", ""),
                    "group_title": attrs.get("group-title", ""),
                    "tvg_chno": attrs.get("tvg-chno", ""),
                }
                channels.append(channel)

            i += 1

        return channels

    @staticmethod
    async def fetch_and_parse(url: str, username: str = None, password: str = None) -> List[Dict]:
        """Fetch M3U playlist from URL and parse it"""
        import httpx
        
        # Build URL with credentials if provided
        if username and password:
            if "?" in url:
                url += f"&username={username}&password={password}"
            else:
                url += f"?username={username}&password={password}"

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return M3UParser.parse(resp.text)
