"""Serve the website and convert colors in Python. Run: python server.py"""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import numpy as np
from converter import SPACES

WEB = Path(__file__).parent / "web"

def convert_color(rgb):
    """rgb is three integers 0..255. Returns values and rebuilt RGB per space."""
    result = {}
    for name, (forward, inverse, *_) in SPACES.items():
        values = forward(np.array(rgb) / 255)
        back = np.round(np.clip(inverse(values), 0, 1) * 255).astype(int)
        result[name] = {"values": values.tolist(), "back": back.tolist()}
    return result

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/api/convert":
            return super().do_GET()
        query = parse_qs(url.query)
        try:
            rgb = [int(query[key][0]) for key in ("r", "g", "b")]
            if not all(0 <= v <= 255 for v in rgb):
                raise ValueError
        except (KeyError, ValueError):
            return self.send_json(400, {"error": "r, g, b must be integers 0..255"})
        self.send_json(200, convert_color(rgb))

    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def make_server(port=8000):
    return ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(WEB)))

if __name__ == "__main__":
    with make_server() as server:
        print("Open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")
