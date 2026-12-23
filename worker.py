import sys, os, json, time, urllib.request, urllib.error

name = sys.argv[1]
token = sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, "state_%s.json" % name)
state = {"name": name, "polls": 0, "last": None, "err": None, "started": time.time()}
url = "https://api.telegram.org/bot%s/getUpdates?timeout=25" % token

while True:
    try:
        with urllib.request.urlopen(url, timeout=40) as r:
            state["last"] = "%s %s" % (r.status, r.read(80).decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        state["last"] = "HTTP %s %s" % (e.code, e.read(80).decode("utf-8", "replace"))
    except Exception as e:
        state["err"] = repr(e)
    state["polls"] += 1
    state["uptime_s"] = int(time.time() - state["started"])
    try:
        with open(path, "w") as f:
            json.dump(state, f)
    except Exception:
        pass
