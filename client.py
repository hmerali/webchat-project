"""
Simple TCP chat client: sends what you type and prints what the other user sends.
"""

import socket
import threading

HOST = "127.0.0.1"
PORT = 5555
BUFFER_SIZE = 4096


def receive_loop(sock):
    """
    Keep reading from the server and print incoming messages.
    Runs in a background thread so the main thread can keep asking for input.
    """
    while True:
        try:
            data = sock.recv(BUFFER_SIZE)
            if not data:
                print("\n[Disconnected from server.]")
                break
            # Show the other user's message without breaking the input line too badly
            text = data.decode("utf-8", errors="replace")
            print(f"\nOther: {text}", end="")
        except OSError:
            break


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print(f"Connecting to {HOST}:{PORT} ...")
    sock.connect((HOST, PORT))
    print("Connected. Type a message and press Enter to send. Ctrl+C to quit.\n")

    # Background thread listens for messages while we type in the main thread
    receiver = threading.Thread(target=receive_loop, args=(sock,), daemon=True)
    receiver.start()

    try:
        while True:
            line = input("You: ")
            if line == "":
                continue
            # Send as UTF-8 bytes so the server can forward them unchanged
            sock.sendall((line + "\n").encode("utf-8"))
    except (KeyboardInterrupt, BrokenPipeError, ConnectionResetError):
        print("\nLeaving chat.")
    finally:
        sock.close()


if __name__ == "__main__":
    main()


# -----------------------------------------------------------------------------
# HOW TO RUN (same as in server.py comments)
# -----------------------------------------------------------------------------
#
# 1) In one terminal, start the server:
#      python3 server.py
#
# 2) Open two more terminals and run the client in each:
#      python3 client.py
#      python3 client.py
#
# 3) Test messaging:
#    - Terminal A: type "Hello from A" and press Enter.
#    - Terminal B: you should see "Other: Hello from A".
#    - Terminal B: type a reply and press Enter; Terminal A should see it.
#
# Order matters: start the server first, then both clients. The first client
# waits until the second connects before the server starts relaying.
# -----------------------------------------------------------------------------
