import socket
import threading
import time

# --- Server Configuration ---
HOST = '0.0.0.0'  # Listen on all available network interfaces
PORT = 9999
MAX_CLIENTS = 5   # Maximum number of concurrent clients

# Predefined valid credentials (username: password)
VALID_CREDENTIALS = {
    "user1": "pass1",
    "alice": "secret",
    "bob": "password123",
    "admin": "adminpass"
}

# --- Threading and Client Tracking ---
active_clients_count = 0
client_count_lock = threading.Lock() # To safely update active_clients_count

def handle_client(client_socket, addr):
    global active_clients_count
    print(f"[SERVER] Handling connection from {addr}. Active clients: {active_clients_count}")

    try:
        # Receive username
        client_socket.send("USERNAME: ".encode('utf-8'))
        username = client_socket.recv(1024).decode('utf-8').strip()

        # Receive password
        client_socket.send("PASSWORD: ".encode('utf-8'))
        password = client_socket.recv(1024).decode('utf-8').strip()

        print(f"[SERVER] Received credentials from {addr}: User='{username}', Pass='{password}'")

        # Verify credentials
        if VALID_CREDENTIALS.get(username) == password:
            response = "LOGIN_SUCCESS"
            print(f"[SERVER] Login successful for {username} from {addr}")
            client_socket.send(response.encode('utf-8'))
            # For this example, the connection is closed after successful login.
            # In a real app, you might keep it open for further interaction.
        else:
            response = "LOGIN_FAILED"
            print(f"[SERVER] Login failed for {username} from {addr}")
            client_socket.send(response.encode('utf-8'))
            # In a real app, you might allow retries or disconnect here.

    except ConnectionResetError:
        print(f"[SERVER] Client {addr} disconnected unexpectedly.")
    except Exception as e:
        print(f"[SERVER] Error handling client {addr}: {e}")
    finally:
        client_socket.close()
        with client_count_lock: # Safely decrement the count
            active_clients_count -= 1
        print(f"[SERVER] Connection with {addr} closed. Active clients: {active_clients_count}")

def main():
    global active_clients_count
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # Allows reusing the address quickly after server restart
    server.bind((HOST, PORT))
    server.listen(MAX_CLIENTS) # Max number of queued connections
    print(f"[SERVER] Listening on {HOST}:{PORT}...")
    print(f"[SERVER] Max concurrent clients allowed: {MAX_CLIENTS}")

    while True:
        with client_count_lock: # Safely check the count
            if active_clients_count >= MAX_CLIENTS:
                print(f"[SERVER] Max client limit reached ({MAX_CLIENTS}). Refusing new connection attempt.")
                # We still need to accept the connection briefly to send a refusal message
                # or the client might hang waiting.
                try:
                    temp_client_socket, addr = server.accept()
                    temp_client_socket.send("SERVER_FULL".encode('utf-8'))
                    temp_client_socket.close()
                    print(f"[SERVER] Sent 'SERVER_FULL' to {addr} and closed connection.")
                except Exception as e:
                    print(f"[SERVER] Error handling refusal connection: {e}")
                continue # Continue to check the count again

        client_socket, addr = server.accept()
        with client_count_lock: # Safely increment the count
            active_clients_count += 1
        print(f"[SERVER] Accepted connection from {addr}")
        
        client_handler = threading.Thread(target=handle_client, args=(client_socket, addr))
        client_handler.start()

if __name__ == "__main__":
    main()
