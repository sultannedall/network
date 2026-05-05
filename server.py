import socket
import threading
import time
HOST = '0.0.0.0'
TCP_PORT = 7147
UDP_PORT = 7148
# TCP Counters
tcp_message_count = 0
tcp_running = True
# UDP Counters
udp_received_packets = {}
udp_packet_count = 0
udp_running = True
def tcp_server():
    global tcp_message_count, tcp_running
    tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    tcp_sock.bind((HOST, TCP_PORT))
    tcp_sock.listen(1)
    print("[TCP SERVER] Listening on port", TCP_PORT)
    try:
        conn, addr = tcp_sock.accept()
        print("[TCP SERVER] Connection from", addr)
        ack_count = 0
        while True:
            data = conn.recv(1024).decode().strip()
            if not data:
                break
            print("[TCP SERVER] Received:", data)
            if data == "HELLO SERVER":
                print("[TCP SERVER] Greeting received")
                conn.sendall(b"ACK0")
            elif data == "DONE":
                print("[TCP SERVER] Client finished")
                print("[TCP SERVER] Total messages received:", tcp_message_count)
                tcp_running = False
                break
            elif data.startswith("Message"):
                tcp_message_count += 1
                ack_count += 1
                ack_msg = f"ACK{ack_count}".encode()
                conn.sendall(ack_msg)
                print(f"[TCP SERVER] Sent {ack_msg.decode()}")
        conn.close()
    finally:
        tcp_sock.close()
        print("[TCP SERVER] Closed")
def udp_server():
    global udp_packet_count, udp_running, udp_received_packets
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    udp_sock.bind((HOST, UDP_PORT))
    udp_sock.settimeout(3)  # 3 second timeout to detect end of transmission
    print("[UDP SERVER] Listening on port", UDP_PORT)
    try:
        while udp_running:
            try:
                data, addr = udp_sock.recvfrom(1024)
                packet_str = data.decode().strip()
                if packet_str.startswith("Packet-"):
                    packet_num = int(packet_str.split("-")[1])
                    udp_received_packets[packet_num] = True
                    udp_packet_count += 1
                    if udp_packet_count % 50 == 0:
                        print(f"[UDP SERVER] Received {udp_packet_count} packets...")
            except socket.timeout:
                # No more packets received within timeout
                if udp_packet_count > 0:
                    break
            except Exception as e:
                print(f"[UDP SERVER] Error: {e}")
                continue
    finally:
        # Analyze UDP results
        print("\n[UDP SERVER] ===== UDP Analysis =====")
        print(f"[UDP SERVER] Total packets received: {udp_packet_count}")
        # Find missing packets
        missing_packets = []
        for i in range(1, 201):
            if i not in udp_received_packets:
                missing_packets.append(i)
        print(f"[UDP SERVER] Missing packets: {len(missing_packets)}")
        if missing_packets and len(missing_packets) <= 20:
            print(f"[UDP SERVER] Missing packet numbers: {missing_packets}")
        # Detect out-of-order packets
        out_of_order_count = 0
        received_list = sorted(udp_received_packets.keys())
        for i in range(1, len(received_list)):
            if received_list[i] < received_list[i-1]:
                out_of_order_count += 1
        print(f"[UDP SERVER] Out-of-order packets detected: {out_of_order_count}")
        print("[UDP SERVER] ================================\n")
        udp_sock.close()
        print("[UDP SERVER] Closed")
# Start both servers
tcp_thread = threading.Thread(target=tcp_server)
udp_thread = threading.Thread(target=udp_server)
tcp_thread.start()
udp_thread.start()
tcp_thread.join()
# Let UDP server run for a bit longer
time.sleep(5)
udp_running = False
udp_thread.join()
print("[SERVER] Shutdown complete")
