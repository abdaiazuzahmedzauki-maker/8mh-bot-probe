import os, json, subprocess, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = {"support": "000000:TESTA", "signup": "000000:TESTB"}
procs = {}

for name, token in BOTS.items():
    procs[name] = subprocess.Popen([sys.executable, os.path.join(HERE, "worker.py"), name, token])

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        out = {"time": int(time.time()), "procs": {}}
        for name, p in procs.items():
            st = {}
            try:
                with open(os.path.join(HERE, "state_%s.json" % name)) as f:
                    st = json.load(f)
            except Exception as e:
                st = {"error": repr(e)}
            out["procs"][name] = {"pid": p.pid, "alive": p.poll() is None, "state": st}
        body = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

port = int(os.environ.get("PORT", "8080"))
HTTPServer(("0.0.0.0", port), H).serve_forever()
