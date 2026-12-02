import uuid
from typing import Any, Optional

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


def ok(data: Any = None, message: str = "ok", trace_id: Optional[str] = None) -> dict[str, Any]:
    return {
        "code": 0,
        "message": message,
        "traceId": trace_id or str(uuid.uuid4()),
        "data": data,
    }


class BusinessException(Exception):
    def __init__(self, message: str, code: int = 40001, http_status: int = 400):
        self.message = message
        self.code = code
        self.http_status = http_status
        super().__init__(message)


class TraceIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        trace_id = request.headers.get("X-Trace-Id") or str(uuid.uuid4())
        request.state.trace_id = trace_id
        response = await call_next(request)
        response.headers["X-Trace-Id"] = trace_id
        return response


def business_exception_handler(request: Request, exc: BusinessException) -> JSONResponse:
    trace_id = getattr(request.state, "trace_id", str(uuid.uuid4()))
    return JSONResponse(
        status_code=exc.http_status,
        content={"code": exc.code, "message": exc.message, "traceId": trace_id, "data": None},
    )


def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    trace_id = getattr(request.state, "trace_id", str(uuid.uuid4()))
    return JSONResponse(
        status_code=500,
        content={
            "code": 50000,
            "message": "INTERNAL_ERROR",
            "traceId": trace_id,
            "data": None,
        },
    )
