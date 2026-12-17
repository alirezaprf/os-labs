import socket
from threading import Thread, Event, Lock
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
        self.alive = False
        self.set(None)


subs = {}
registry = Lock()


def ping_client(conn: socket.socket, lock: MsgLock, addr):
    conn.settimeout(2)
    failed = 0
    while lock.alive:
        try:
            conn.sendall(b"Ping\n")
            x = conn.recv(BUFFER).decode()
            if x == "Pong":
                failed = 0
                print(addr, 'ping alive : ')
            else:
                raise ConnectionError()
        except OSError:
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
            conn.settimeout(5)
            with conn.makefile("rb") as stream:
                data = stream.readline(BUFFER + 1)
            if not data.endswith(b"\n") or len(data) > BUFFER:
                return
            data = data[:-1]
            if data:

                data = data.decode()
                data = data.split("-")
                cmd = data[0]
                if cmd == "Publish":
                    # ---------------------------------------------------------------------------- #
                    #                                    Publish                                   #
                    # ---------------------------------------------------------------------------- #
                    topic = data[1]
                    msg = "-".join(data[2:])

                    with registry:
                        listeners = list(subs.get(topic, []))
                    for lock in listeners:
                        lock.set(msg)

                    conn.sendall(b"PubAck")
                    return
                elif cmd == "Subscribe":
                    # ---------------------------------------------------------------------------- #
                    #                                   Subscribe                                  #
                    # ---------------------------------------------------------------------------- #
                    topic = data[1]
                    lock = MsgLock()
                    with registry:
                        subs.setdefault(topic, []).append(lock)
                    try:
                        conn.sendall(b"SubAck\n")
                        Thread(target=ping_client, args=(conn, lock, addr), daemon=True).start()
                        while True:
                            lock.wait()
                            if not lock.alive:
                                break
                            message = lock.msg
                            lock.clear()
                            if message is not None:
                                conn.sendall(f"Message-{message}\n".encode())
                    finally:
                        lock.close()
                        with registry:
                            subs[topic].remove(lock)
                            if not subs[topic]:
                                del subs[topic]
                elif cmd == "Ping":
                    conn.sendall(b"Pong")
    except (OSError, UnicodeError, IndexError):
        print('Connection error: ', addr)

    print('Disconnected -x- ', addr)


def serve(port=PORT):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, port))
        s.listen()
        print(f"Listening on {s.getsockname()[1]}", flush=True)
        while True:
            conn, addr = s.accept()
            Thread(target=handler, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=PORT)
    serve(parser.parse_args().port)
