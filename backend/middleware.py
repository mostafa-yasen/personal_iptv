import time
import json
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from logger import request_logger


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all HTTP requests and responses"""

    async def dispatch(self, request: Request, call_next):
        # Generate request ID
        request_id = f"{int(time.time() * 1000)}"
        
        # Log request
        request_logger.info(
            f"[{request_id}] {request.method} {request.url.path} | "
            f"Client: {request.client.host if request.client else 'unknown'} | "
            f"Query: {dict(request.query_params)}"
        )

        # Record start time
        start_time = time.time()

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration = time.time() - start_time

        # Log response
        request_logger.info(
            f"[{request_id}] {request.method} {request.url.path} | "
            f"Status: {response.status_code} | "
            f"Duration: {duration:.3f}s"
        )

        # Add custom header with request ID
        response.headers["X-Request-ID"] = request_id

        return response
