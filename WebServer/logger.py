from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime
from pathlib import Path
import hmac

TOKEN = (Path.home() / ".logger_token").read_text().strip()

class Handler(BaseHTTPRequestHandler):
    timeout = 5  # drop stalled connections

    def do_POST(self):
        sent = self.headers.get("X-Token", "")
        if not hmac.compare_digest(sent.encode(), TOKEN.encode()):
            self.send_error(401)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 32:
                raise ValueError
            value = float(self.rfile.read(length))
            if not -40 <= value <= 150:
                raise ValueError
        except ValueError:
            self.send_error(400)
            return
        row = f"{datetime.now().isoformat(timespec='seconds')},{value}"
        with open("readings.csv", "a") as f:
            f.write(row + "\n")
        print(row)
        self.send_response(200)
        self.end_headers()

print("Logger listening on port 8081", flush=True)
HTTPServer(("0.0.0.0", 8081), Handler).serve_forever()
