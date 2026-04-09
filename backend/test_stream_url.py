#!/usr/bin/env python3
"""Quick test to verify stream URL generation"""

import sys
import httpx
import asyncio

async def test_stream_url():
    # Test parameters - adjust these based on your setup
    playlist_id = 14  # Change to your playlist ID
    stream_id = 1020304  # Change to a valid stream ID
    stream_type = "live"  # or "vod" or "series"
    
    url = f"http://localhost:8000/xtream/stream_url/{playlist_id}/{stream_id}?stream_type={stream_type}"
    
    print(f"Testing: {url}")
    print("-" * 80)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if "url" in data:
                    print(f"\n✅ Stream URL generated successfully:")
                    print(f"   {data['url']}")
                else:
                    print("\n❌ No 'url' field in response")
            else:
                print(f"\n❌ Failed with status {response.status_code}")
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_stream_url())
