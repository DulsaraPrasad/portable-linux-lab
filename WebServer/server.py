
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import shutil
import socket
import time
import platform

previous_cpu = None

def get_cpu():
    global previous_cpu

    try:
        with open("/proc/stat") as f:
            values = list(map(int, f.readline().split()[1:]))

        idle = values[3] + values[4]
        total = sum(values)
        current = (total, idle)

        usage = 0

        if previous_cpu:
            total_diff = total - previous_cpu[0]
            idle_diff = idle - previous_cpu[1]

            if total_diff > 0:
                usage = (1 - idle_diff / total_diff) * 100

        previous_cpu = current
        return round(usage, 1)

    except (OSError, ValueError, IndexError):
        return None


def get_memory():
    try:
        data = {}

        with open("/proc/meminfo") as f:
            for line in f:
                key, value = line.split(":", 1)
                data[key] = int(value.split()[0])

        total = data["MemTotal"]
        available = data.get("MemAvailable", data.get("MemFree", 0))

        return {
            "total_mb": round(total / 1024, 1),
            "used_mb": round((total - available) / 1024, 1)
        }
    except (OSError, ValueError):
        return None


class Dashboard(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/api/status":
            storage = shutil.disk_usage(os.path.expanduser("~"))

            data = {
                "hostname": socket.gethostname(),
                "platform": platform.system(),
                "architecture": platform.machine(),
                "python": platform.python_version(),
                "cpu_percent": get_cpu(),
                "memory": get_memory(),
                "storage_free_gb": round(storage.free / 1024**3, 2),
                "uptime": self.get_uptime()
            }

            body = json.dumps(data).encode()

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif self.path == "/":
            html = PAGE.encode()

            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)

        else:
            self.send_error(404)

    def get_uptime(self):
        try:
            with open("/proc/uptime") as f:
                return round(float(f.read().split()[0]) / 3600, 2)
        except (OSError, ValueError):
            return None


PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Portable Linux Lab</title>
<style>
body {
    margin: 0;
    padding: 25px;
    background: #101827;
    color: #e8edf5;
    font-family: Arial, sans-serif;
}
header { margin-bottom: 25px; }
h1 { color: #55e6a5; }
.grid {
    display: grid;
    grid-template-columns: repeat(auto-fit,minmax(190px,1fr));
    gap: 15px;
}
.card {
    background: #1d293b;
    padding: 22px;
    border-radius: 12px;
}
.value {
    font-size: 28px;
    color: #55e6a5;
    margin-top: 12px;
}
small { color: #9aa9bd; }
footer { margin-top: 25px; color: #9aa9bd; }
</style>
</head>
<body>
<header>
<h1>PORTABLE LINUX LAB</h1>
<p>Remote Tablet Monitoring Dashboard</p>
<small>Connected to your Android tablet</small>
</header>

<div class="grid">
<div class="card">
<small>CPU Usage</small>
<div class="value" id="cpu">Loading...</div>
</div>
<div class="card">
<small>RAM Used</small>
<div class="value" id="ram">Loading...</div>
</div>
<div class="card">
<small>RAM Total</small>
<div class="value" id="total">Loading...</div>
</div>
<div class="card">
<small>Free Storage</small>
<div class="value" id="disk">Loading...</div>
</div>
<div class="card">
<small>System Uptime</small>
<div class="value" id="uptime">Loading...</div>
</div>
<div class="card">
<small>Architecture</small>
<div class="value" id="arch">Loading...</div>
</div>
</div>

<div class="card" style="margin-top:20px">
<h3>Device Information</h3>
<p id="device">Loading...</p>
<p id="python">Loading...</p>
</div>

<footer>
Live updates every 2 seconds | Portable Linux Lab
</footer>

<script>
async function update() {
    try {
        const response = await fetch('/api/status');
        const d = await response.json();

        document.getElementById('cpu').textContent =
            d.cpu_percent === null ? 'N/A' : d.cpu_percent + '%';

        document.getElementById('ram').textContent =
            d.memory ? d.memory.used_mb + ' MB' : 'N/A';

        document.getElementById('total').textContent =
            d.memory ? d.memory.total_mb + ' MB' : 'N/A';

        document.getElementById('disk').textContent =
            d.storage_free_gb + ' GB';

        document.getElementById('uptime').textContent =
            d.uptime === null ? 'N/A' : d.uptime + ' hrs';

        document.getElementById('arch').textContent =
            d.architecture;

        document.getElementById('device').textContent =
            d.hostname + ' | ' + d.platform;

        document.getElementById('python').textContent =
            'Python ' + d.python;

    } catch (error) {
        document.getElementById('device').textContent =
            'Connection lost. Retrying...';
    }
}

update();
setInterval(update, 2000);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), Dashboard)

    print("===================================")
    print(" PORTABLE LINUX LAB WEB SERVER")
    print("===================================")
    print("Server running on port 8080")
    print("Open http://172.20.10.3:8080")
    print("Press CTRL+C to stop")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
