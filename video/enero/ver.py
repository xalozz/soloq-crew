"""Sirve la carpeta de vídeo para ver el tráiler con la música: python ver.py  ->  http://localhost:8124/enero/ver.html"""
import functools
import http.server
from pathlib import Path

H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parent.parent))
http.server.ThreadingHTTPServer(("127.0.0.1", 8124), H).serve_forever()
