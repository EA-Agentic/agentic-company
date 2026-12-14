"""Serve a built frontend and a disposable API from the same loopback origin."""
from contextlib import contextmanager
import socket
import threading
import time

import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


@contextmanager
def serve(app, dist):
    web = FastAPI()
    web.mount("/assets", StaticFiles(directory=dist / "assets"))

    @web.get("/{spa_path:path}", include_in_schema=False)
    def index(spa_path: str):
        return FileResponse(dist / "index.html")

    async def site(scope, receive, send):
        handler = app if scope["path"].startswith("/api/") else web
        await handler(scope, receive, send)

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(site, lifespan="off", log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            yield f"http://127.0.0.1:{sock.getsockname()[1]}"
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive()
