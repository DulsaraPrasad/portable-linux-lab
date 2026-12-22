from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime
from pathlib import Path
import hashlib, hmac, time

KEY = (Path.home() / ".logger_token").read_text().strip().encode()
last_ts = 0

class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def do_POST(self):
        global last_ts
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 64:
                raise ValueError
            body = self.rfile.read(length)
            good = hmac.new(KEY, body, hashlib.sha256).hexdigest()
            sent = self.headers.get("X-Sig", "")
            if not hmac.compare_digest(sent.encode(), good.encode()):
                self.send_error(401)
                return
            ts_text, value_text = body.decode().split(",")
            ts, value = int(ts_text), float(value_text)
            if abs(time.time() - ts) > 120 or ts <= last_ts:
                self.send_error(401)
                return
            if not -40 <= value <= 150:
                raise ValueError
        except ValueError:
            self.send_error(400)
            return
        last_ts = ts
        row = f"{datetime.now().isoformat(timespec='seconds')},{value}"
        with open("readings.csv", "a") as f:
            f.write(row + "\n")
        print(row)
        self.send_response(200)
        self.end_headers()

print("Signed logger listening on port 8081", flush=True)
HTTPServer(("0.0.0.0", 8081), Handler).serve_forever()
