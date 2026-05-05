import socket
import time
import threading
SERVER_IP = '127.0.0.1'
TCP_PORT = 7147
UDP_PORT = 7148

def tcp_client():
    print("[TCP CLIENT] Starting...")
    tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        tcp_sock.connect((SERVER_IP, TCP_PORT))
        print(f"[TCP CLIENT] Connected to server at {SERVER_IP}:{TCP_PORT}")
        # Send HELLO SERVER
        tcp_sock.sendall(b"HELLO SERVER")
        print("[TCP CLIENT] Sent: HELLO SERVER")
        ack = tcp_sock.recv(1024).decode()
        print(f"[TCP CLIENT] Received: {ack}")
        # Send 10 messages
        for i in range(1, 11):
            message = f"Message {i}".encode()
            tcp_sock.sendall(message)
            print(f"[TCP CLIENT] Sent: Message {i}")
            ack = tcp_sock.recv(1024).decode()
            print(f"[TCP CLIENT] Received: {ack}")
            time.sleep(0.1)  # Small delay between messages
        # Send DONE
        tcp_sock.sendall(b"DONE")
        print("[TCP CLIENT] Sent: DONE")
        tcp_sock.close()
        print("[TCP CLIENT] Closed connection")
    except Exception as e:
        print(f"[TCP CLIENT] Error: {e}")
    finally:
        tcp_sock.close()
def udp_client():
    print("[UDP CLIENT] Starting...")
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Send 200 packets
        for i in range(1, 201):
            packet = f"Packet-{i}".encode()
            udp_sock.sendto(packet, (SERVER_IP, UDP_PORT))
            if i % 50 == 0:
                print(f"[UDP CLIENT] Sent {i} packets...")
            time.sleep(0.01)  # Small delay between packets
        print("[UDP CLIENT] All 200 packets sent")
    except Exception as e:
        print(f"[UDP CLIENT] Error: {e}")
    finally:
        udp_sock.close()
        print("[UDP CLIENT] Closed connection")
# Run TCP and UDP clients in parallel
print("=" * 50)
print("CLIENT STARTING")
print("=" * 50)
tcp_thread = threading.Thread(target=tcp_client)
udp_thread = threading.Thread(target=udp_client)
tcp_thread.start()
time.sleep(0.5)  # Small delay to ensure TCP connection is established first
udp_thread.start()
tcp_thread.join()
udp_thread.join()
print("=" * 50)
print("CLIENT FINISHED")
print("=" * 50)
