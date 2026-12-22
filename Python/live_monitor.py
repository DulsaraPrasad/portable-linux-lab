
import os
import time
import shutil
import platform

def cpu_stats():
    with open("/proc/stat") as f:
        values = list(map(int, f.readline().split()[1:]))

    idle = values[3] + values[4]
    total = sum(values)
    return total, idle

def cpu_usage(previous, current):
    total_diff = current[0] - previous[0]
    idle_diff = current[1] - previous[1]

    if total_diff <= 0:
        return 0.0

    return (1 - idle_diff / total_diff) * 100

def memory_info():
    data = {}

    with open("/proc/meminfo") as f:
        for line in f:
            key, value = line.split(":", 1)
            data[key] = int(value.split()[0])

    total = data["MemTotal"]
    available = data.get("MemAvailable", data.get("MemFree", 0))

    used = total - available
    return used / 1024, total / 1024

previous = cpu_stats()

try:
    while True:
        time.sleep(2)

        current = cpu_stats()
        cpu = cpu_usage(previous, current)
        previous = current

        used, total = memory_info()
        disk = shutil.disk_usage(os.path.expanduser("~"))

        os.system("clear")

        print("=" * 40)
        print("       PORTABLE LINUX LAB")
        print("          LIVE MONITOR")
        print("=" * 40)

        print(f"CPU Usage : {cpu:.1f}%")
        print(f"RAM Used  : {used:.1f} MB")
        print(f"RAM Total : {total:.1f} MB")
        print(f"Disk Free : {disk.free / 1024**3:.2f} GB")
        print(f"Platform  : {platform.machine()}")

        print("=" * 40)
        print("Refresh interval: 2 seconds")
        print("Press CTRL+C to exit")

except KeyboardInterrupt:
    print("\nMonitoring stopped.")
