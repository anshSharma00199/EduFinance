"""Bound write traffic and JSON body sizes before parsing, per application worker."""

from collections import OrderedDict
from time import monotonic

from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class RequestLimits:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.windows: OrderedDict[tuple[str, str], tuple[float, int]] = OrderedDict()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] != "POST":
            await self.app(scope, receive, send)
            return
        request = Request(scope, receive)
        endpoint = request.url.path.rstrip("/")
        report = endpoint == "/api/v1/reports"
        limit = 6 if report else 30
        if endpoint.startswith("/api/v1/calculations/") or report:
            key = (request.client.host if request.client else "unknown", endpoint)
            now = monotonic()
            start, count = self.windows.get(key, (now, 0))
            if now - start >= 60:
                start, count = now, 0
            if count >= limit:
                await JSONResponse(
                    {"detail": "Too many requests. Retry in a minute."},
                    429,
                    headers={"Retry-After": "60"},
                )(scope, receive, send)
                return
            self.windows[key] = start, count + 1
            if len(self.windows) > 10000:
                self.windows.popitem(last=False)
        size = 1048576 if report else 65536
        buffer = bytearray()
        async for chunk in request.stream():
            if len(buffer) + len(chunk) > size:
                await JSONResponse({"detail": "Request too large"}, 413)(scope, receive, send)
                return
            buffer.extend(chunk)
        delivered = False

        async def read() -> Message:
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(buffer), "more_body": False}

        await self.app(scope, read, send)
