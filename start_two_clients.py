import subprocess
import sys
import os

# Path to the client.py script in the current working directory
CLIENT_PATH = os.path.join(os.getcwd(), "client.py")

# List to store process objects for each launched client
clients = []

# Launch two separate client instances
for i in range(2):
    # Start client.py using the same Python interpreter running this script
    p = subprocess.Popen([sys.executable, CLIENT_PATH])
    clients.append(p)

# Wait for both clients to finish before exiting the script
for p in clients:
    p.wait()
