"""
socket_client.py - Simple TCP client for CYB333 Week 2 project.

Connects to the server, sends messages typed by the user, and prints the
server's reply. Type "quit" to disconnect cleanly.
"""
import socket
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5000
BUFFER_SIZE = 1024
TIMEOUT = 5          # seconds to wait before giving up


def log(message):
    """Print a message with a timestamp (useful for screenshots)."""
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {message}")


def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.settimeout(TIMEOUT)
    try:
        client.connect((HOST, PORT))
        log(f"Connected to server at {HOST}:{PORT}")
        while True:
            message = input("Message to send (type 'quit' to exit): ").strip()
            if not message:
                continue                  # ignore empty input
            client.sendall(message.encode("utf-8"))
            reply = client.recv(BUFFER_SIZE).decode("utf-8")
            log(f"Server replied: {reply}")
            if message.lower() == "quit":
                break
        log("Disconnected cleanly")
    except ConnectionRefusedError:
        log(f"Connection refused: no server is running on {HOST}:{PORT}")
    except socket.timeout:
        log("Connection timed out")
    except OSError as err:
        log(f"Socket error: {err}")
    finally:
        client.close()


if __name__ == "__main__":
    main()
