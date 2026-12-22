
import socket
import subprocess
import platform

print("=" * 45)
print("       PORTABLE LINUX LAB")
print("         NETWORK LAB")
print("=" * 45)

# Hostname
print("\n[1] DEVICE INFORMATION")
print("Hostname:", socket.gethostname())
print("Platform:", platform.system())

# Local IP
print("\n[2] LOCAL NETWORK")

try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("192.0.2.1", 80))
    local_ip = s.getsockname()[0]
    s.close()
    print("Local IP:", local_ip)
except OSError:
    print("Local IP: Unavailable")

# DNS lookup
print("\n[3] DNS TEST")

try:
    address = socket.gethostbyname("google.com")
    print("Google DNS resolution:", address)
except socket.gaierror:
    print("DNS resolution failed")

# Internet connectivity
print("\n[4] INTERNET CONNECTIVITY")

try:
    connection = socket.create_connection(
        ("1.1.1.1", 443), timeout=5
    )
    connection.close()
    print("Internet connection: Available")
except OSError:
    print("Internet connection: Unavailable")

print("\n" + "=" * 45)
print("Network diagnostics completed.")
print("=" * 45)
