#!/usr/bin/env python3
# Croow App - CRW dosyalarını internet olmadan açan masaüstü uygulaması.
# Copyright (C) 2026  Alper Pektas
# Bu program GNU Affero Genel Kamu Lisansı sürüm 3 ile lisanslanmıştır (LICENSE, NOTICE).
"""
Croow App

Bilgisayarda yerel bir Croow motoru başlatır ve sitenin arayüzünü tarayıcıda açar.
Her şey bu bilgisayarda çalışır; internete hiçbir şey gönderilmez.

Kullanım:
    CroowApp                 -> arayüzü açar
    CroowApp dosya.crw       -> dosyayı doğrudan açar (çift tıklama / "Birlikte aç")

Hafıza (isteğe bağlı): universal_roots.crwm dosyası uygulamanın yanına ya da
~/.croow/ klasörüne konursa "Detaylandır" o hafızanın piksel yollarını kullanır.
Detaylı CRW dosyaları kendi yollarını taşıdığı için hafıza olmadan da aynen açılır.
"""
import json
import os
import socket
import sys
import threading
import time
import webbrowser
from urllib.parse import urlparse

FROZEN = getattr(sys, "frozen", False)
BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
EXE_DIR = os.path.dirname(sys.executable if FROZEN else os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.expanduser("~"), ".croow")
os.makedirs(DATA_DIR, exist_ok=True)


def _find_memory():
    for cand in (os.path.join(EXE_DIR, "universal_roots.crwm"), os.path.join(DATA_DIR, "universal_roots.crwm")):
        if os.path.exists(cand):
            return cand
    return os.path.join(DATA_DIR, "universal_roots.crwm")      # yoksa boş hafıza (yalnızca okunur)


MEMORY_PATH = _find_memory()
os.environ["CROOW_ROOTS"] = MEMORY_PATH
os.environ["CROOW_JOBS"] = os.path.join(DATA_DIR, "jobs")
os.environ["CROOW_SITE_LEARN"] = "0"                            # uygulama hiçbir şey öğrenmez
if not FROZEN:
    sys.path.insert(0, os.path.join(BASE, "..", "api"))

import croow_server as cs                                      # noqa: E402

SITE_FILE = os.path.join(BASE, "site", "index.html") if FROZEN else os.path.join(BASE, "..", "site", "index.html")
NOTICE_FILE = os.path.join(BASE, "NOTICE") if FROZEN else os.path.join(BASE, "..", "NOTICE")
INITIAL = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) else None
IDLE_EXIT_SECONDS = 90          # tarayıcı sekmesi kapanınca uygulama kendiliğinden kapanır
_last_ping = time.time() + 60   # ilk açılışa süre tanı


class AppHandler(cs.CroowServer):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        global _last_ping
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            with open(SITE_FILE, encoding="utf-8") as f:
                html = f.read()
            m = cs.MEMORY.summary()
            app_info = {"memory_roots": m["roots"], "paths": m.get("paths", 0),
                        "memory_file": MEMORY_PATH if os.path.exists(MEMORY_PATH) else None,
                        "initial": os.path.basename(INITIAL) if INITIAL else None}
            inject = f"<script>window.CROOW_APP = {json.dumps(app_info)};</script>\n    <script>"
            html = html.replace("<script>", inject, 1)
            return self._send(200, html.encode("utf-8"), "text/html; charset=utf-8")
        if path == "/api/ping":
            _last_ping = time.time()
            return self._json(200, {"ok": True})
        if path == "/api/initial":
            if not INITIAL:
                return self._json(404, {"error": "yok"})
            with open(INITIAL, "rb") as f:
                return self._send(200, f.read(), "application/octet-stream")
        if path == "/NOTICE":
            with open(NOTICE_FILE, "rb") as f:
                return self._send(200, f.read(), "text/plain; charset=utf-8")
        return super().do_GET()


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _watchdog(server):
    """Sekme kapanınca (ping gelmeyince) ve yapılan iş yoksa uygulamayı kapatır."""
    while True:
        time.sleep(5)
        with cs.JOBS_LOCK:
            busy = any(j.get("status") in ("queued", "running") for j in cs.JOBS.values())
        if not busy and time.time() - _last_ping > IDLE_EXIT_SECONDS:
            print("Tarayıcı sekmesi kapandı, Croow App kapanıyor.", flush=True)
            server.shutdown()
            return


def main():
    port = int(os.environ.get("CROOW_APP_PORT", "0")) or _free_port()
    server = cs.http.server.ThreadingHTTPServer(("127.0.0.1", port), AppHandler)
    url = f"http://127.0.0.1:{port}/"
    m = cs.MEMORY.summary()
    print("=" * 60)
    print(" Croow App çalışıyor (internet gerekmez)")
    print(f" Adres  : {url}")
    print(f" Hafıza : {m['roots']:,} kök, {m.get('paths', 0):,} piksel yolu"
          + ("" if os.path.exists(MEMORY_PATH) else "  (hafıza dosyası yok)"))
    if INITIAL:
        print(f" Dosya  : {INITIAL}")
    print(" Kapatmak için bu pencereyi kapatın ya da tarayıcı sekmesini kapatın.")
    print("=" * 60, flush=True)
    threading.Thread(target=_watchdog, args=(server,), daemon=True).start()
    if os.environ.get("CROOW_NO_BROWSER") != "1":
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
