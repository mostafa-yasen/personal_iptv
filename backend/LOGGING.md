# Logging System Documentation

## Overview

The backend now includes a comprehensive logging system that tracks all requests, responses, and application events.

## Log Files

All logs are stored in the `backend/logs/` directory:

- **`requests.log`** - HTTP request/response logs (from middleware)
- **`app.log`** - General application logs
- **`xtream.log`** - Xtream Codes API specific logs

## Log Rotation

All log files use rotating file handlers:
- Maximum file size: 10MB
- Backup count: 5 files
- When a log reaches 10MB, it's rotated to `*.log.1`, `*.log.2`, etc.

## Log Levels

- **DEBUG**: Detailed information for debugging (response data, headers, etc.)
- **INFO**: General informational messages (requests, successful operations)
- **WARNING**: Warning messages (missing data, unusual conditions)
- **ERROR**: Error messages with stack traces

## What Gets Logged

### Request Logs (`requests.log`)

Every HTTP request logs:
- Request ID
- HTTP method
- URL path
- Client IP
- Query parameters
- Response status code
- Request duration

Example:
```
2025-12-15 10:15:33 - INFO - [1734256533000] GET /xtream/vod/14 | Client: 127.0.0.1 | Query: {}
2025-12-15 10:15:35 - INFO - [1734256533000] GET /xtream/vod/14 | Status: 200 | Duration: 2.145s
```

### Xtream Logs (`xtream.log`)

Detailed Xtream API interactions:
- Client initialization
- API requests (with URLs)
- Response status codes
- Response data samples
- Error messages with stack traces

Example:
```
2025-12-15 10:15:33 - iptv.xtream - INFO - [xtream_client.py:24] - XtreamClient initialized - Server: egy.nvpro.tv, Username: 647382910kt
2025-12-15 10:15:33 - iptv.xtream - INFO - [xtream_client.py:73] - Fetching VOD streams from egy.nvpro.tv
2025-12-15 10:15:35 - iptv.xtream - DEBUG - [xtream_client.py:83] - VOD streams response status: 200
2025-12-15 10:15:35 - iptv.xtream - INFO - [xtream_client.py:88] - Retrieved 1 VOD streams from egy.nvpro.tv
2025-12-15 10:15:35 - iptv.xtream - DEBUG - [xtream_client.py:91] - First VOD stream sample: {'stream_id': 20304050, 'name': 'شاهد الخطآ', ...}
```

### Application Logs (`app.log`)

General application events:
- Database initialization
- Router registrations
- API endpoint calls
- Business logic events

## Viewing Logs

### View live logs (tail):

```bash
# All requests
tail -f backend/logs/requests.log

# Xtream API logs
tail -f backend/logs/xtream.log

# Application logs
tail -f backend/logs/app.log
```

### View last N lines:

```bash
tail -n 50 backend/logs/xtream.log
```

### Search logs:

```bash
# Find all VOD requests
grep "VOD" backend/logs/xtream.log

# Find errors
grep "ERROR" backend/logs/app.log

# Find specific playlist
grep "playlist ID: 14" backend/logs/xtream.log
```

## Using Logger in Code

```python
from logger import get_logger

# Get logger for your module
logger = get_logger("iptv.yourmodule")

# Log messages
logger.debug("Detailed debug info")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message", exc_info=True)  # Includes stack trace
```

## Troubleshooting with Logs

### Empty VOD Response

Check `xtream.log` for:
```bash
grep "VOD" backend/logs/xtream.log
```

Look for:
- Response status codes (should be 200)
- Response data type
- Number of items returned
- Error messages

### Cloudflare Issues

Look for 403 status codes:
```bash
grep "403" backend/logs/xtream.log
```

### Performance Issues

Check request durations in `requests.log`:
```bash
grep "Duration" backend/logs/requests.log | grep -E "[0-9]{2,}\."
```

## Log Cleanup

To manually clean old logs:
```bash
# Remove all logs
rm -rf backend/logs/*.log*

# Logs will be recreated automatically on next startup
```
