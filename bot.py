import os, time, threading, json, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

START = time.time()
PORT = int(os.environ.get("PORT", "8080"))
STATE = {"polls": 0, "last_http": None, "last_error": None, "started": START}

def long_poll():
    # Long-poll the Telegram Bot API with a deliberately invalid token:
    # proves outbound HTTPS to api.telegram.org and a persistent poll loop.
    url = "https://api.telegram.org/bot000000:TEST/getUpdates?timeout=25"
    while True:
        t0 = time.time()
        try:
            with urllib.request.urlopen(url, timeout=40) as r:
                body = r.read(200).decode("utf-8", "replace")
                STATE["last_http"] = f"{r.status} {body[:120]}"
        except urllib.error.HTTPError as e:
            STATE["last_http"] = f"HTTP {e.code} {e.read(120).decode('utf-8','replace')}"
        except Exception as e:
            STATE["last_error"] = repr(e)
        STATE["polls"] += 1
        dt = time.time() - t0
        if dt < 5:
            time.sleep(5 - dt)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        STATE["uptime_s"] = int(time.time() - START)
        b = json.dumps(STATE).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def log_message(self, *a):
        pass

threading.Thread(target=long_poll, daemon=True).start()
print("probe bot starting, port", PORT, flush=True)
HTTPServer(("0.0.0.0", PORT), H).serve_forever()
