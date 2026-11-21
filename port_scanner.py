"""
port_scanner.py - Simple TCP port scanner for CYB333 Week 2 project.

Uses a TCP connect scan (socket.connect_ex). For this course it is limited
to localhost and scanme.nmap.org, the only targets authorized for the
assignment. A short delay between ports keeps the scan gentle.

Examples:
    python port_scanner.py -H 127.0.0.1 -p 21,22,80,443
    python port_scanner.py -H 127.0.0.1 -s 4990 -e 5010
    python port_scanner.py -H scanme.nmap.org -p 22,80
"""
import argparse
import socket
import time
from datetime import datetime

# Only these targets may be scanned for the assignment
ALLOWED_HOSTS = {"127.0.0.1", "localhost", "scanme.nmap.org"}
MIN_PORT = 1
MAX_PORT = 65535
TIMEOUT = 0.5        # seconds to wait for each port
DEFAULT_DELAY = 0.05  # seconds to pause between ports


def log(message):
    """Print a message with a timestamp (useful for screenshots)."""
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {message}")


def parse_ports(port_list, start, end):
    """Return a sorted list of valid port numbers, or raise ValueError."""
    if port_list:
        ports = [int(p) for p in port_list.split(",")]   # ValueError if not numbers
    else:
        if start is None or end is None:
            raise ValueError("give either -p or both -s and -e")
        if start > end:
            raise ValueError("start port must not be greater than end port")
        ports = list(range(start, end + 1))
    for port in ports:
        if not MIN_PORT <= port <= MAX_PORT:
            raise ValueError(f"port {port} is outside {MIN_PORT}-{MAX_PORT}")
    return sorted(set(ports))


def is_open(ip, port, timeout):
    """Return True if a TCP connection to ip:port succeeds."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        return sock.connect_ex((ip, port)) == 0   # 0 means the connection worked
    except OSError:
        return False
    finally:
        sock.close()                              # always close the socket


def scan(ip, ports, delay, open_only, timeout):
    """Scan each port, print the status, and return the list of open ports."""
    open_ports = []
    for port in ports:
        if is_open(ip, port, timeout):
            open_ports.append(port)
            log(f"Port {port}: OPEN")
        elif not open_only:
            log(f"Port {port}: closed")
        time.sleep(delay)                         # be gentle with the target
    return open_ports


def main():
    parser = argparse.ArgumentParser(description="Simple TCP port scanner")
    parser.add_argument("-H", "--host", required=True, help="target host")
    parser.add_argument("-p", "--ports", help="comma-separated ports, e.g. 22,80,443")
    parser.add_argument("-s", "--start", type=int, help="first port in a range")
    parser.add_argument("-e", "--end", type=int, help="last port in a range")
    parser.add_argument("-d", "--delay", type=float, default=DEFAULT_DELAY,
                        help="seconds to wait between ports")
    parser.add_argument("-t", "--timeout", type=float, default=TIMEOUT,
                        help="seconds to wait for each port")
    parser.add_argument("--open-only", action="store_true",
                        help="hide closed ports in the output")
    args = parser.parse_args()

    # Validate the ports first
    try:
        ports = parse_ports(args.ports, args.start, args.end)
    except ValueError as err:
        log(f"Invalid input: {err}")
        return

    # Resolve the host name; failure here means the host cannot be reached
    try:
        ip = socket.gethostbyname(args.host)
    except socket.gaierror:
        log(f"Error: cannot resolve host '{args.host}' (unreachable)")
        return

    # Refuse anything that is not an authorized target
    if args.host.lower() not in ALLOWED_HOSTS:
        log(f"Refused: '{args.host}' is not an authorized target for this assignment")
        return

    log(f"Starting scan of {args.host} ({ip}), {len(ports)} port(s)")
    started = time.perf_counter()
    try:
        open_ports = scan(ip, ports, args.delay, args.open_only, args.timeout)
    except KeyboardInterrupt:
        log("Scan stopped by user")
        return
    elapsed = time.perf_counter() - started
    log(f"Scan complete in {elapsed:.2f} seconds")
    log(f"Open: {open_ports if open_ports else 'none'} | "
        f"Closed: {len(ports) - len(open_ports)}")


if __name__ == "__main__":
    main()