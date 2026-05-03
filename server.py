"""
Simple TCP chat relay server: accepts two clients and forwards each message
to the other client.
"""

import socket
import threading

HOST = "127.0.0.1"
PORT = 5555
# How many bytes to read at a time from the socket (enough for typical chat lines)
BUFFER_SIZE = 4096


def forward_messages(from_client, to_client, label):
    """
    Read lines from from_client and send them to to_client.
    Runs in its own thread so both directions can work at the same time.
    """
    while True:
        try:
            data = from_client.recv(BUFFER_SIZE)
            if not data:
                # Empty bytes means the other side closed the connection
                print(f"[{label}] disconnected.")
                break
            to_client.sendall(data)
        except (BrokenPipeError, ConnectionResetError, OSError):
            break


def main():
    # Create a TCP socket the server will listen on
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Allow quick restart without "address already in use" errors during development
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(2)

    print(f"Server listening on {HOST}:{PORT}")
    print("Waiting for two clients to connect...")

    client_a, addr_a = server_socket.accept()
    print(f"Client A connected from {addr_a}")

    client_b, addr_b = server_socket.accept()
    print(f"Client B connected from {addr_b}")
    print("Relaying messages between A and B. Press Ctrl+C to stop.")

    # Two threads: A -> B and B -> A, so messages can flow both ways without blocking
    thread_a_to_b = threading.Thread(
        target=forward_messages,
        args=(client_a, client_b, "Client A"),
        daemon=True,
    )
    thread_b_to_a = threading.Thread(
        target=forward_messages,
        args=(client_b, client_a, "Client B"),
        daemon=True,
    )

    thread_a_to_b.start()
    thread_b_to_a.start()

    # Wait until both relay threads finish (e.g. after disconnects)
    thread_a_to_b.join()
    thread_b_to_a.join()

    client_a.close()
    client_b.close()
    server_socket.close()
    print("Server shut down.")


if __name__ == "__main__":
    main()


# -----------------------------------------------------------------------------
# HOW TO RUN
# -----------------------------------------------------------------------------
#
# 1) Start the server (one terminal):
#      python3 server.py
#
#    You should see "Waiting for two clients to connect..." then it will wait.
#
# 2) Start two clients (two separate terminals):
#      python3 client.py
#      python3 client.py
#
#    After both connect, you can type in each terminal and press Enter to send.
#
# 3) Test Client A -> Client B:
#    - In the first client terminal, type a message and press Enter.
#    - In the second client terminal, you should see that message appear.
#    - Do the same from the second terminal; the first should see it.
#
#    The server only forwards bytes between the two sockets; it does not show
#    the chat text in the server terminal (except disconnect notices).
# -----------------------------------------------------------------------------
