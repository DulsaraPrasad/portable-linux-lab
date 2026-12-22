from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

CSV = Path(__file__).with_name("readings.csv")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        rows = CSV.read_text().splitlines()[-100:] if CSV.exists() else []
        v = [float(r.split(",")[1]) for r in rows]
        page = "<meta http-equiv='refresh' content='5'><h2>Sensor readings</h2>"
        if v:
            lo, hi = min(v), max(v)
            pts = " ".join(
                f"{i * 600 / max(len(v) - 1, 1):.1f},{280 - (x - lo) / (hi - lo or 1) * 260:.1f}"
                for i, x in enumerate(v))
            page += (f"<p>Latest {v[-1]} | min {lo} | max {hi}</p>"
                     f"<svg viewBox='0 0 600 300' width='100%'><polyline points='{pts}' "
                     "fill='none' stroke='red' stroke-width='2'/></svg>")
        else:
            page += "<p>No readings yet.</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())

print("Graph on port 8082", flush=True)
HTTPServer(("0.0.0.0", 8082), Handler).serve_forever()
