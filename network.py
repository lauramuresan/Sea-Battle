import socket
import json

TCP_PORT = 6000
BUFFER = 4096


class NetworkClient:

    def __init__(self):
        # TCP socket (created on connect)
        self.sock = None
        # Buffer used to assemble full JSON messages
        self.buffer = ""
        # Tracks whether the client is currently connected
        self.connected = False

    def discover_server(self):
        """
        For now, server discovery is simplified.
        Since the server runs locally, always return localhost.
        """
        return "127.0.0.1"

    def connect(self, server_ip):
        """
        Establishes a TCP connection to the Battleship server.
        If the connection succeeds, the socket becomes usable.
        """
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((server_ip, TCP_PORT))
            self.connected = True
            print(f"Connected to server at {server_ip}:{TCP_PORT}")
        except Exception as e:
            print(f"Connection error: {e}")
            self.connected = False

    def send(self, obj):
        """
        Sends a JSON message to the server.
        Each message ends with a newline because the server reads line-by-line.
        """
        if not self.connected or self.sock is None:
            print("Cannot send - not connected")
            return

        data = json.dumps(obj) + "\n"
        try:
            self.sock.send(data.encode())
            print(f"Sent: {obj}")
        except Exception as e:
            print(f"Send error: {e}")
            self.connected = False

    def receive_all(self):
        """
        Receives ALL available messages from the server.
        The server sends JSON lines separated by '\n',
        so we may receive multiple messages in a single TCP packet.

        This method:
        1. Reads everything available from the socket (non-blocking)
        2. Appends it to the buffer
        3. Extracts complete JSON lines
        4. Decodes each line into a Python dict
        5. Returns a list of all parsed messages
        """
        if not self.connected or self.sock is None:
            return []

        messages = []

        try:
            # Temporarily set socket to non-blocking with a tiny timeout
            self.sock.settimeout(0.01)
            data = b""

            # Read all available bytes
            while True:
                try:
                    chunk = self.sock.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                except (socket.timeout, BlockingIOError):
                    # No more data available
                    break

            # Append new bytes to the internal buffer
            if data:
                self.buffer += data.decode('utf-8', errors='ignore')

        except Exception as e:
            print(f"Receive error: {e}")
            return []
        finally:
            # Restore blocking behavior
            self.sock.settimeout(None)

        # Extract ALL complete lines
        while "\n" in self.buffer:
            line, self.buffer = self.buffer.split("\n", 1)
            line = line.strip()

            if line:
                try:
                    print(f"Raw received: {line}")
                    messages.append(json.loads(line))
                except json.JSONDecodeError as e:
                    print(f"JSON decode error: {e} for line: {line}")
                    # Skip invalid JSON but keep processing
                    continue

        return messages

    def receive(self):
        """
        Compatibility wrapper for older code:
        Returns only the FIRST available message, or None.
        """
        messages = self.receive_all()
        return messages[0] if messages else None
