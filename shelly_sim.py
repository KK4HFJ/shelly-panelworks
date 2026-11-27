"""
A pretend Shelly Plug US Gen4, for trying the panel without the plug.

It answers the same local RPC calls the real plug does (Gen2/Gen3/Gen4 API):

    GET /rpc/Shelly.GetDeviceInfo
    GET /rpc/Switch.GetStatus?id=0
    GET /rpc/Switch.Set?id=0&on=true|false
    GET /rpc/Switch.Toggle?id=0

The "load" is a refrigerator: the compressor cycles on and off, with a start-up surge.
Energy (aenergy.total, in watt-hours) only counts while the relay is on.

    python shelly_sim.py              # listens on 127.0.0.1:8099
    python shelly_sim.py --port 8100

Then point the panel at it:   set SHELLY_HOST=127.0.0.1:8099   (Linux/macOS: export ...)
"""
import argparse
import json
import math
import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

LOCK = threading.Lock()
STATE = {"on": True, "wh": 1873.42, "t0": time.time(), "last": time.time(), "temp": 31.0}


def load_watts(now):
    """A fridge: 14-minute cycle, compressor on for 6 of them, a surge as it starts."""
    phase = (now - STATE["t0"]) % 840
    if phase < 360:
        surge = 380 * math.exp(-phase / 2.5)           # the start-up surge dies away in seconds
        return 118 + surge + random.uniform(-2.5, 2.5)
    return 3.2 + random.uniform(-0.3, 0.3)             # lights, controls, defrost timer


def status():
    with LOCK:
        now = time.time()
        watts = load_watts(now) if STATE["on"] else 0.0
        STATE["wh"] += watts * (now - STATE["last"]) / 3600.0
        STATE["last"] = now
        STATE["temp"] += ((34 if STATE["on"] else 27) - STATE["temp"]) * 0.01
        volts = 120.4 + 1.2 * math.sin(now / 37) + random.uniform(-0.4, 0.4) - watts * 0.002
        return {
            "id": 0, "source": "init", "output": STATE["on"],
            "apower": round(watts, 1), "voltage": round(volts, 1), "freq": round(60 + random.uniform(-0.02, 0.02), 2),
            "current": round(watts / volts, 3),
            "aenergy": {"total": round(STATE["wh"], 3), "by_minute": [0, 0, 0], "minute_ts": int(now) // 60 * 60},
            "ret_aenergy": {"total": 0, "by_minute": [0, 0, 0], "minute_ts": int(now) // 60 * 60},
            "temperature": {"tC": round(STATE["temp"], 1), "tF": round(STATE["temp"] * 9 / 5 + 32, 1)},
        }


DEVICE_INFO = {"name": "Fridge", "id": "shellyplugusg4-simulator", "mac": "000000000000", "slot": 1,
               "model": "S4PL-00116US", "gen": 4, "fw_id": "simulator", "ver": "1.6.2", "app": "PlugUSG4",
               "auth_en": False, "auth_domain": None}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/rpc/Shelly.GetDeviceInfo":
            return self.reply(DEVICE_INFO)
        if q.get("id", "0") != "0":
            return self.reply({"code": -105, "message": "Argument 'id', value %s not found!" % q.get("id")}, 404)
        if u.path == "/rpc/Switch.GetStatus":
            return self.reply(status())
        if u.path in ("/rpc/Switch.Set", "/rpc/Switch.Toggle"):
            with LOCK:
                was_on = STATE["on"]
                if u.path.endswith("Toggle"):
                    STATE["on"] = not was_on
                elif q.get("on", "").lower() in ("true", "false"):
                    STATE["on"] = q["on"].lower() == "true"
                else:
                    return self.reply({"code": -103, "message": "Missing required argument 'on'!"}, 400)
                if STATE["on"] and not was_on:
                    STATE["t0"] = time.time()          # the compressor starts when power returns
            return self.reply({"was_on": was_on})
        self.reply({"code": 404, "message": "No handler for " + u.path}, 404)

    def reply(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):            # one short line per call
        print(time.strftime("%H:%M:%S"), self.command, self.path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8099)
    a = ap.parse_args()
    print(f"Pretend Shelly Plug US Gen4 on http://{a.host}:{a.port}/  (Ctrl+C to stop)")
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
