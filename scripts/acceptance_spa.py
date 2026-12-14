"""Serve a built frontend and a disposable API from the same loopback origin."""
from contextlib import contextmanager
import socket
import threading
import time

import uvicorn
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


@contextmanager
def serve(app, dist):
    app.mount("/assets", StaticFiles(directory=dist / "assets"))

    @app.get("/{spa_path:path}", include_in_schema=False)
    def index(spa_path: str):
        return FileResponse(dist / "index.html")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, lifespan="off", log_level="error"))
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
