"""
socket_server.py - Simple TCP server for CYB333 Week 2 project.

Listens on localhost, accepts one client at a time, and replies to each
message it receives. A client can end the session by sending "quit".
"""
import socket
from datetime import datetime

HOST = "127.0.0.1"   # localhost only, so the server is not exposed to the network
PORT = 5000          # any unused port above 1024 works
BUFFER_SIZE = 1024   # maximum bytes to read at once


def log(message):
    """Print a message with a timestamp (useful for screenshots)."""
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {message}")


def handle_client(conn, addr):
    """Receive messages from one client and send a response to each."""
    log(f"Client connected from {addr[0]}:{addr[1]}")
    while True:
        data = conn.recv(BUFFER_SIZE)
        if not data:                      # empty bytes means the client closed
            log("Client closed the connection")
            break
        message = data.decode("utf-8").strip()
        log(f"Received: {message}")
        if message.lower() == "quit":
            conn.sendall(b"Goodbye")
            log("Client requested disconnect")
            break
        conn.sendall(f"Server received: {message}".encode("utf-8"))


def main():
    # AF_INET = IPv4, SOCK_STREAM = TCP
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Lets the port be reused right away after the server stops
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((HOST, PORT))
        server.listen(1)
        log(f"Server listening on {HOST}:{PORT} (press Ctrl+C to stop)")
        server.settimeout(1.0)
        while True:
            try:
                conn, addr = server.accept()
            except socket.timeout:
                continue
            try:
                handle_client(conn, addr)
            except ConnectionResetError:
                log("Client connection was reset unexpectedly")
            finally:
                conn.close()              # always close the client socket
                log("Connection closed, waiting for next client")
    except OSError as err:
        log(f"Socket error: {err}")
    except KeyboardInterrupt:
        log("Server stopped by user")
    finally:
        server.close()
        log("Server socket closed")


if __name__ == "__main__":
    main()
