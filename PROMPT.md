
# ✅ IPTV Client Implementation**

**Your task:**
Implement a complete, production-ready **IPTV client** that works with IPTV providers using **Xtream Codes API** and **M3U/HLS** streaming.
You are expected to design the system architecture, implement all modules, and produce clean, well-documented, testable code.

---

## **1. IPTV Standard Compatibility Requirements**

You must support the two industry-standard IPTV access mechanisms:

### **A) Xtream Codes API (JSON API)**

All data (channels, categories, VOD, series, EPG) must be retrieved through the following format:

```
http://<server>:<port>/player_api.php?username=<user>&password=<pass>&action=<action>
```

Required actions to implement:

* `get_live_streams`
* `get_live_categories`
* `get_vod_streams`
* `get_vod_categories`
* `get_series`
* `get_series_categories`
* `get_simple_data_table` (EPG)
* `get_url` if needed for stream validation

### **B) M3U & M3U_PLUS Playlist Parsing**

Retrieve playlist via:

```
http://<server>:<port>/get.php?username=<user>&password=<pass>&type=m3u_plus&output=mpegts
```

Client must:

* Fetch the M3U playlist
* Parse channel metadata (`EXTINF`, attributes, logos, groups, IDs)
* Extract the final streaming URLs
* Expose them to the UI in a structured format

---

## **2. Streaming Requirements**

You must provide stream URLs in standard IPTV formats:

* **HLS (`*.m3u8`)**
* **MPEG-TS (`*.ts`)**
* Auto-detect and fallback when one fails

Implement:

* Stream validation
* Heart-beat or auto-retry if stream drops
* Fast channel switching
* Buffer control configuration

---

## **3. Architecture Requirements**

Follow a modular, extensible architecture with clear boundaries:

### **Core Modules**

1. **AuthModule**

   * Stores server URL, port, username, password
   * Validates credentials using the Xtream Codes API (`player_api.php?action=get_live_streams` or `get_user_info`)

2. **APIClient**

   * Makes authenticated requests
   * Handles error states (invalid login, server offline, expired subscription, etc.)
   * Caches results when possible

3. **M3UParser**

   * Converts playlist text → structured objects
   * Extracts tvg-name, tvg-logo, group-title, channel id, URL
   * Handles malformed playlists

4. **XtreamAPIParser**

   * Converts JSON → structured channel / movie / series objects
   * Also processes categories and EPG

5. **EPGModule**

   * Uses `get_simple_data_table`
   * Converts raw EPG entries into usable timelines
   * Supports now/next data

6. **PlaybackModule**

   * Wraps player implementation (depending on platform):

     * Android → ExoPlayer
     * iOS → AVPlayer
     * Web → hls.js / video.js
   * Supports:

     * HLS
     * MPEG-TS
     * Adaptive bitrate
     * Error recovery

7. **UI (optional depending on platform)**
   Build a clear set of views:

   * Login screen
   * Live TV list (with search + category filters)
   * Movies list
   * Series list
   * Player view with channel info, now/next EPG
   * Settings

---

## **4. Functionality Requirements**

You must implement:

### **A) Login & Server Validation**

* Validate server URL, port, username & password
* Detect if provider uses HTTPS or HTTP
* Handle missing or incorrect ports gracefully
* Auto-detect `/player_api.php` availability

### **B) Channel Lists**

Support:

* Live TV category → channel list
* VOD category → movies
* Series category → series → seasons → episodes

### **C) Channel Playback**

Implement:

* Channel logo, name, category
* EPG now & next
* Auto-reload on error
* Bitrate switching if supported

### **D) Search**

* Full/Partial text search across live + VOD + series

### **E) Local Caching**

Cache:

* Channel metadata
* Logos
* EPG
* Last played channel

---

## **5. Error Handling Requirements**

All of the following must be implemented:

* Invalid login (wrong username/password)
* Expired subscription
* Server offline
* Playlist empty (Empty State Image)
* Missing categories
* Streams returning 403/404/timeout
* Fallback to alternative URL or protocol
* Graceful recovery with retries

---

## **6. Code Quality Requirements**

Your output must include:

* Complete implementation
* Clean architecture
* Comments and documentation
* Configuration settings
* Dependency list / installation steps
* Unit tests for:

  * M3U parser
  * Xtream API parser
  * EPG parser
  * Authentication
* Integration tests where relevant

The final implementation must be production-grade.

---

## **7. Output Format (Important)**

When producing code:

* Use file-separated output (`filename.ext:` followed by code)
* Include explanations only when helpful
* Ensure code is directly runnable
* Use platform-appropriate language/framework (Python for Desktop & Backend, React.js for Web & Frontend)
* Include examples of how the client is started

---

# 🔥 **End of Prompt**

Give me the full implementation following the above instructions.
