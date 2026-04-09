from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import contextlib
import os
import socket
import threading
import time
import webbrowser


HOST = "127.0.0.1"
PORT_START = 8000
PORT_END = 8010


def find_port() -> int:
    for port in range(PORT_START, PORT_END + 1):
        with contextlib.closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            if sock.connect_ex((HOST, port)) != 0:
                return port
    raise RuntimeError(f"No free port found in range {PORT_START}-{PORT_END}")


def open_browser(target: str) -> None:
    time.sleep(1.0)
    webbrowser.open(target)


def main() -> None:
    root = Path(__file__).resolve().parent
    os.chdir(root)
    port = find_port()
    target = f"http://{HOST}:{port}/showcase.html"

    print(f"Serving frontend from: {root}")
    print(f"Open in browser: {target}")
    print("Press Ctrl+C to stop the preview server.")

    threading.Thread(target=open_browser, args=(target,), daemon=True).start()

    server = ThreadingHTTPServer((HOST, port), SimpleHTTPRequestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping preview server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
