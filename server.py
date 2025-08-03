import socket
import threading
import time


HOST = 'localhost'
PORT = 5050
ADDRESS = (HOST, PORT)
HEADER = 64
NAME_HEADER = 10
DISCONNECT = "!DISCONNECT"
FORMAT = 'utf-8'

# set of client connections
clients = set()
clients_lock = threading.Lock()



def msg_send_back(msg):

    # encode the msg and msg length into bytes
    msg = msg.encode(FORMAT)                   
    msg_len = str(len(msg)).encode(FORMAT)

    # checks if the msg is not too much long
    if len(msg_len) > (HEADER + NAME_HEADER + 1):
        print(f"Can't send this msg to others : Msg too long")
        return
    
    # makes the length of the len(msg) = 64 bytes by adding " "
    msg_len += b' ' * ((HEADER + NAME_HEADER + 1) - len(msg_len))
  
    with clients_lock:
        # lock other threads from doing anything while one thread is sending the msg
        for client in clients:
            client.send(msg_len)
            client.send(msg)


def handle_client(conn, address, name):
    time.sleep(0.1)

    # sends the active connections and the new connection info to the client if a new client is connected
    new_conn_msg = f"[ACTIVE CONNECTIONS : {threading.active_count() - 1}] {name} connected"
    msg_send_back(new_conn_msg)

    # shows new connection
    print(f"[NEW CONNECTION] {name, address} connected to server")

    try:
        connected = True
        while connected:
            msg_length = conn.recv(64).decode()

            if msg_length:

                msg_length = int(msg_length)
                msg = conn.recv(msg_length).decode()

                msg_main = f"[{name}] {msg}"
                print(msg_main)
                print()

                msg_send_back(msg_main)

                if msg == DISCONNECT:
                    connected = False
    finally:
        # remove the client from client list if the client has sent disconnect msg
        with clients_lock:
            clients.remove(conn)
        
        conn.close()
        
        # send others who disconnected
        msg_send_back(f"[ {name}  DISCONNECTED]")
        print(f'[[{name}] {address} DISCONNECTED]')


def start_conn():
    print("[CHAT SERVER] SERVER IS STARTING...")

    server.listen(15)
    print(f"SERVER is listening on PORT:{PORT}")

    while True:
        # accept the connections
        conn, address = server.accept()

        with clients_lock:
            clients.add(conn)

        size_name = conn.recv(NAME_HEADER).decode()
        name = conn.recv(int(size_name)).decode()

        # create a new thread for client
        t = threading.Thread(target=handle_client, args=(conn, address, name))
        t.start()

        print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")


if __name__ == '__main__':
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        server.bind(ADDRESS)

    except socket.error as e:
        print(e)

    start_conn()
