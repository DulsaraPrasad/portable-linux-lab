
import os
import platform
import shutil
import socket
import time

def get_memory():
    info = {}

    try:
        with open("/proc/meminfo") as file:
            for line in file:
                key, value = line.split(":", 1)
                info[key] = value.strip()
    except OSError:
        return "Unavailable"

    total = info.get("MemTotal", "Unknown")
    available = info.get("MemAvailable", "Unknown")

    return f"Total: {total} | Available: {available}"


def get_storage():
    usage = shutil.disk_usage(os.path.expanduser("~"))
    total = usage.total / (1024 ** 3)
    free = usage.free / (1024 ** 3)

    return f"Total: {total:.2f} GB | Free: {free:.2f} GB"


def get_uptime():
    try:
        with open("/proc/uptime") as file:
            seconds = float(file.read().split()[0])
        return f"{seconds / 3600:.2f} hours"
    except (OSError, ValueError):
        return "Unavailable"


print("=" * 45)
print("          PORTABLE LINUX LAB")
print("             SYSTEM MONITOR")
print("=" * 45)

print("Hostname       :", socket.gethostname())
print("Architecture   :", platform.machine())
print("Operating system:", platform.system())
print("Python version :", platform.python_version())
print("CPU cores      :", os.cpu_count())
print("Memory         :", get_memory())
print("Storage        :", get_storage())
print("System uptime  :", get_uptime())

print("=" * 45)
print("Monitoring completed successfully.")
