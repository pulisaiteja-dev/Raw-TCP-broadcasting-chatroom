# raw TCP server
# Commands to run:
# step 1: run this using the command: python echo_server.py
# step 2: install ncat for windows.
# step 3: run the command: ncat localhost 9000


import socket
import sys
import signal
import threading

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('localhost', 7007))
server.listen(3)

# ✅ Timeout allows the loop to check for Ctrl+C every 1 second
server.settimeout(1.0)

print("Listening on port 7007... (Ctrl+C to stop)")

clients = []
clients_lock = threading.Lock()

def shutdown():
    print("\nShutting down server...")
    server.close()
    sys.exit(0)

signal.signal(signal.SIGINT, shutdown)

def broadcast(message, sender_conn):
    with clients_lock:
        for client in clients:
            if client != sender_conn:
                try:
                    client.sendall(message)
                except:
                    clients.remove(client)

def handle_client(conn, addr):
    with clients_lock:
        clients.append(conn)
    print(f"Connected: {addr} | Total clients: {len(clients)}")
    conn.sendall(b"Name: ")
    name = conn.recv(1024)
    conn.sendall(f"Welcome to the chatroom!\n".encode('utf-8'))
    while True:
        try:
            # conn.sendall(f"{name.decode('utf-8').strip()}".encode('utf-8') + b": ")
            data = conn.recv(1024)
            if not data:
                break
            plain_text = data.decode('utf-8').strip()
            if data.decode('utf-8').strip() in ('quit', 'exit'):
                break
            if plain_text:
                message = f"{name.decode('utf-8').strip()}: {plain_text}\n".encode('utf-8')
                broadcast(message, conn)
                # conn.sendall(f"{name.decode('utf-8').strip()}: {plain_text}\n".encode('utf-8'))
        except Exception as e: 
            print(f"Error: {e}")
            break
    with clients_lock:
        clients.remove(conn)
    
    print(f"Disconnected: {addr} | Total clients: {len(clients)}")
    conn.close()

while True:
    try:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.daemon = True
        thread.start()
        print(f"Active connections: {threading.active_count() - 1}")
    except socket.timeout:
        continue