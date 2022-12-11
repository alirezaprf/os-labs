import socket
from threading import Thread, Event
import time
HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
PORT = 1373    # Port to listen on (non-privileged ports are > 1023)
BUFFER = 1024


class MsgLock(Event):
    def __init__(self) -> None:
        super().__init__()
        self.msg = ""
        self.alive = True

    def set(self, msg) -> None:
        self.msg = msg
        return super().set()

    def close(self):
        self.set(None)
        self.alive = False


subs = {}


def ping_client(conn: socket.socket, lock: MsgLock, addr):
    conn.settimeout(2)
    failed = 0
    while True:
        try:
            conn.sendall(b"Ping")
            x = conn.recv(BUFFER).decode()
            if x  == "Pong":
                failed = 0
                print(addr, 'ping alive : ')
            else:
                raise Exception()
        except:
            failed += 1

        if failed:
            print("Ping ",addr, f"{failed = }")
            if failed == 3:
                conn.close()
                lock.close()
                print("Closing ", addr)
                return
        time.sleep(10)


def handler(conn: socket.socket, addr: tuple):
    try:
        with conn:
            print('Connected -->>', *addr)
            while True:
                data = conn.recv(BUFFER)
                if not data:
                    break

                data = data.decode()
                data = data.split("-")
                cmd = data[0]
                if cmd == "Publish":
                    # ---------------------------------------------------------------------------- #
                    #                                    Publish                                   #
                    # ---------------------------------------------------------------------------- #
                    topic = data[1]
                    msg = "-".join(data[2:])

                    for lock in subs.get(topic, []):
                        lock: MsgLock
                        lock.set(msg)

                    conn.sendall(b"PubAck")
                    break
                elif cmd == "Subscribe":
                    # ---------------------------------------------------------------------------- #
                    #                                   Subscribe                                  #
                    # ---------------------------------------------------------------------------- #
                    topic = data[1]
                    conn.sendall(b"SubAck")
                    lock = MsgLock()
                    if subs.get(topic) is None:
                        subs[topic] = []

                    subs[topic].append(lock)
                    Thread(target=ping_client, args=(conn, lock, addr)).start()
                    print("asdasda")
                    while True:
                        lock.wait()
                        if not lock.alive:
                            break
                        conn.sendall(str.encode("Message-" + lock.msg))
                        lock.clear()
                if cmd == "Ping":
                    conn.sendall(b"Pong")
                    break
                else:
                    break
    except:
        print('Error Occured: ', addr)

    print('Disconnected -x- ', addr)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()

    while True:
        conn, addr = s.accept()
        Thread(target=handler, args=(conn, addr)).start()
