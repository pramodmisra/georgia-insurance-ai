"""
Middleware setup — rate limiting, request logging
"""
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
import time
import logging

logger = logging.getLogger("georgia_insurance_ai")


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = round((time.time() - start) * 1000, 2)
        logger.info(f"{request.method} {request.url.path} → {response.status_code} [{duration}ms]")
        return response


def setup_middleware(app: FastAPI):
    app.add_middleware(LoggingMiddleware)
