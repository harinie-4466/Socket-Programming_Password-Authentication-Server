import socket
import sys

# --- Client Configuration ---
HOST = '127.0.0.1' # Server's IP address (localhost for testing)
PORT = 9999      # Server's port

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        print(f"[CLIENT] Connecting to {HOST}:{PORT}...")
        client.connect((HOST, PORT))
        print("[CLIENT] Connected to server.")

        # Check for immediate server full response
        client.settimeout(5) # Set a timeout for initial response
        initial_response = client.recv(1024).decode('utf-8')
        if initial_response == "SERVER_FULL":
            print("[CLIENT] Server is currently at maximum capacity. Please try again later.")
            client.close()
            return
        elif initial_response != "USERNAME: ": # The first expected prompt
             print(f"[CLIENT] Unexpected initial response from server: {initial_response}")
             client.close()
             return
        
        login_attempts = 0
        max_login_attempts = 3 # Allow a few retries

        while login_attempts < max_login_attempts:
            # Prompt for username
            username = input("[CLIENT] Enter username: ")
            client.send(username.encode('utf-8'))

            # Receive password prompt
            password_prompt = client.recv(1024).decode('utf-8')
            if password_prompt != "PASSWORD: ":
                print(f"[CLIENT] Unexpected server response: {password_prompt}")
                break
            
            # Prompt for password
            password = input("[CLIENT] Enter password: ")
            client.send(password.encode('utf-8'))

            # Receive login verification response
            response = client.recv(1024).decode('utf-8')
            print(f"[CLIENT] Server response: {response}")

            if response == "LOGIN_SUCCESS":
                print("[CLIENT] Login successful! You can now perform actions.")
                # In a real application, you'd proceed with other client logic here
                break # Exit loop on success
            else:
                login_attempts += 1
                if login_attempts < max_login_attempts:
                    print(f"[CLIENT] Login failed. Attempts remaining: {max_login_attempts - login_attempts}. Please try again.")
                else:
                    print("[CLIENT] Max login attempts reached. Disconnecting.")
                    
    except ConnectionRefusedError:
        print(f"[CLIENT] Connection refused. Is the server running on {HOST}:{PORT}?")
    except socket.timeout:
        print("[CLIENT] Connection timed out while waiting for server response.")
    except Exception as e:
        print(f"[CLIENT] An error occurred: {e}")
    finally:
        client.close()
        print("[CLIENT] Disconnected from server.")

if __name__ == "__main__":
    main()
