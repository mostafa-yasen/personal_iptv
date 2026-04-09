#!/usr/bin/env python3
"""Test stream with proper headers"""

import httpx
import asyncio

async def test_with_headers():
    stream_url = "http://egy.nvpro.tv/live/647382910kt/910384756lp/1032.m3u8"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "http://egy.nvpro.tv/",
        "Accept": "*/*"
    }
    
    print(f"Testing: {stream_url}")
    print(f"With headers: {headers}")
    print("-" * 80)
    
    async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
        try:
            response = await client.head(stream_url, headers=headers)
            print(f"✅ Status: {response.status_code}")
            print(f"Headers: {dict(response.headers)}")
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_with_headers())
