#!/usr/bin/env python3
"""Test live stream URL generation"""

import sys
import httpx
import asyncio

async def test_live_stream():
    # Test live stream
    playlist_id = 14
    stream_id = 1032  # From the logs
    stream_type = "live"
    
    url = f"http://localhost:8000/xtream/stream_url/{playlist_id}/{stream_id}?stream_type={stream_type}"
    
    print(f"Testing LIVE stream: {url}")
    print("-" * 80)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url)
            print(f"Status: {response.status_code}")
            data = response.json()
            print(f"Response: {data}")
            
            if response.status_code == 200 and "url" in data:
                print(f"\n✅ Live stream URL generated:")
                print(f"   {data['url']}")
                
                # Test if URL is accessible
                print(f"\nTesting stream accessibility...")
                try:
                    stream_response = await client.head(data['url'], timeout=10, follow_redirects=True)
                    print(f"Stream response: {stream_response.status_code}")
                except Exception as e:
                    print(f"❌ Stream not accessible: {e}")
            else:
                print(f"\n❌ Failed to generate stream URL")
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_live_stream())
