#!/usr/bin/env python3
"""Test the proxy endpoint"""

import httpx
import asyncio

async def test_proxy():
    # Test live stream via proxy
    playlist_id = 14
    stream_id = 1032
    url = f"http://localhost:8000/xtream/proxy/{playlist_id}/{stream_id}?stream_type=live"
    
    print(f"Testing proxy: {url}")
    print("-" * 80)
    
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(url)
            print(f"Status: {response.status_code}")
            print(f"Content-Type: {response.headers.get('content-type')}")
            print(f"Content length: {len(response.content)} bytes")
            print(f"\nFirst 500 characters:")
            print(response.text[:500])
            
            if response.status_code == 200:
                print(f"\n✅ Proxy working! Live stream accessible via proxy")
            else:
                print(f"\n❌ Proxy failed with status {response.status_code}")
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_proxy())
