from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from app.core.logger import set_log_context, clear_log_context
import uuid

class LogContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        rid = str(uuid.uuid4())
        set_log_context(
            request_id=rid,
            path=str(request.url.path),
            method=request.method,
            client=request.client.host
        )
        response = await call_next(request)
        response.headers['X-Request-ID'] = rid  # ← add this
        clear_log_context()
        return response
