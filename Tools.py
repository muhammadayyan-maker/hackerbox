import socket
import ipaddress
import threading
import queue
import time
from datetime import datetime

print("\n🌐 NetSweep — Advanced IP Scanner")
print("💻 Built for HackerBox")
print("🕵️‍♂️ Scan and detect live hosts on your network.\n")

# ============================
# CONFIG
# ============================
subnet = input("Enter subnet (e.g., 192.168.1.0/24): ")
port_range = input("Enter ports to scan (e.g., 20-25 or 80,443): ")
threads = int(input("Enter number of threads (e.g., 100): ") or 100)
timeout = float(input("Timeout in seconds (default 0.5): ") or 0.5)
log_file = f"scan_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

# Parse ports
ports = []
if '-' in port_range:
    start, end = map(int, port_range.split('-'))
    ports = list(range(start, end + 1))
elif ',' in port_range:
    ports = list(map(int, port_range.split(',')))
else:
    ports = [int(port_range)]

# ============================
# SETUP
# ============================
print("\n⚡ Generating IPs...")
ip_net = ipaddress.ip_network(subnet, strict=False)
all_hosts = list(ip_net.hosts())

q = queue.Queue()
lock = threading.Lock()
results = []

# ============================
# SCAN FUNCTION
# ============================
def scan(ip, port):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((str(ip), port))
            with lock:
                result = f"[✅] Host UP: {ip}:{port}"
                print(result)
                results.append(result)
    except:
        pass

def threader():
    while True:
        ip, port = q.get()
        scan(ip, port)
        q.task_done()

# ============================
# THREAD INIT
# ============================
print(f"🚀 Scanning with {threads} threads on ports: {ports}")
start_time = time.time()

for _ in range(threads):
    t = threading.Thread(target=threader, daemon=True)
    t.start()

for ip in all_hosts:
    for port in ports:
        q.put((ip, port))

q.join()

# ============================
# RESULTS
# ============================
end_time = time.time()
with open(log_file, 'w') as f:
    f.write('\n'.join(results))

print(f"\n✅ Scan complete in {round(end_time - start_time, 2)} seconds.")
print(f"📁 Results saved to {log_file}")
