import platform
import os

print("=== PORTABLE LINUX LAB ===")
print("Architecture:", platform.machine())
print("Operating system:", platform.system())
print("Python version:", platform.python_version())
print("CPU cores:", os.cpu_count())
