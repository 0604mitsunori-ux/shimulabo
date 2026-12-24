# -*- coding: utf-8 -*-
"""手元で確かめるためのサーバー（大きなファイルを小分けに送る。http.server だと64KB超で止まることがあるため）
   python -I scripts/_serve_local.py 8795"""
import os, sys, time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class H(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def copyfile(self, src, out):
        while True:
            b = src.read(16384)
            if not b:
                break
            out.write(b); out.flush(); time.sleep(0.0005)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache"); super().end_headers()


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), partial(H, directory=ROOT)).serve_forever()
