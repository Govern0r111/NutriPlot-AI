"""
Response Compression Middleware
Gzip compression for API responses
"""
import gzip
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, StreamingResponse
from starlette.types import ASGIApp
from config import settings

logger = logging.getLogger(__name__)


class GzipMiddleware(BaseHTTPMiddleware):
    """
    Middleware to compress responses with gzip
    Only compresses if:
    - Client accepts gzip encoding
    - Response size exceeds minimum threshold
    - Content type is compressible
    """
    
    def __init__(
        self,
        app: ASGIApp,
        minimum_size: int = 1000,
        compressible_types: set = None
    ):
        super().__init__(app)
        self.minimum_size = minimum_size
        self.compressible_types = compressible_types or {
            "application/json",
            "application/geo+json",
            "text/html",
            "text/plain",
            "text/css",
            "text/javascript",
            "application/javascript",
            "application/xml",
            "text/xml"
        }
    
    async def dispatch(self, request: Request, call_next):
        """Process request and compress response if appropriate"""
        
        # Skip if compression disabled
        if not settings.ENABLE_COMPRESSION:
            return await call_next(request)
        
        # Skip if client doesn't accept gzip
        accept_encoding = request.headers.get("accept-encoding", "")
        if "gzip" not in accept_encoding:
            return await call_next(request)
        
        # Get response
        response = await call_next(request)
        
        # Skip if already compressed
        if "content-encoding" in response.headers:
            return response
        
        # Skip if content type not compressible
        content_type = response.headers.get("content-type", "").split(";")[0].strip()
        if content_type not in self.compressible_types:
            return response
        
        # Get response body
        response_body = b""
        async for chunk in response.body_iterator:
            response_body += chunk
        
        # Skip if body too small
        if len(response_body) < self.minimum_size:
            return Response(
                content=response_body,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.media_type
            )
        
        # Compress response
        compressed_body = gzip.compress(response_body, compresslevel=6)
        compression_ratio = len(compressed_body) / len(response_body)
        
        # Log compression stats
        logger.debug(
            f"Compressed response: {len(response_body)} -> {len(compressed_body)} bytes "
            f"({compression_ratio:.1%} of original)"
        )
        
        # Return compressed response
        headers = dict(response.headers)
        headers["content-encoding"] = "gzip"
        headers["content-length"] = str(len(compressed_body))
        headers["vary"] = "Accept-Encoding"
        
        return Response(
            content=compressed_body,
            status_code=response.status_code,
            headers=headers,
            media_type=response.media_type
        )
