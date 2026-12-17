import socket
from threading import Thread
import argparse

HOST = "127.0.0.1"
PORT = 1373
BUFFER = 1024


parser = argparse.ArgumentParser()
parser.add_argument("--port", type=int, default=PORT)
parser.add_argument("cmd", choices=["ping", "subscribe", "publish"])
parser.add_argument("values", nargs="*")
args = parser.parse_args()
PORT = args.port
cmd = args.cmd
unknownargs = args.values
if (cmd == "ping" and args.values or cmd == "subscribe" and not args.values
        or cmd == "publish" and len(args.values) != 2):
    parser.error("Use ping, subscribe TOPIC..., or publish TOPIC MESSAGE")
topics = args.values[:1] if cmd == "publish" else args.values
if any(not t or "-" in t for t in topics) or any("\n" in v for v in args.values):
    parser.error("Use nonempty topics without hyphens and single-line messages")


def ping():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        s.sendall(str.encode("Ping\n"))

        s.settimeout(10)
        try:
            data = s.recv(BUFFER).decode()
            if data == "Pong":
                print("Pong received")
            else:
                raise ConnectionError()
        except OSError:
            print("no pong :( ")


def publish(topic, message):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        s.sendall(str.encode(f"Publish-{topic}-{message}\n"))

        s.settimeout(10)
        try:
            data = s.recv(BUFFER).decode()
            if data == "PubAck":
                print("your message published successfully")
            else:
                raise ConnectionError()
        except OSError:
            print("your message publishing failed")


def subscribe(topic):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        s.sendall(str.encode(f"Subscribe-{topic}\n"))

        s.settimeout(10)
        with s.makefile("rb") as stream:
            if stream.readline() != b"SubAck\n":
                raise ConnectionError("Subscription failed")
            print(f"{topic} <- subscribed successfully", flush=True)
            s.settimeout(None)
            for line in stream:
                data = line.decode().rstrip("\n")
                if data.startswith("Message-"):
                    print(f"[{topic}] : '{data[8:]}'", flush=True)
                elif data == "Ping":
                    s.sendall(b"Pong")


if cmd == 'publish':
    topic, msg = unknownargs
    publish(topic, msg)

if cmd == 'subscribe':
    for t in unknownargs:
        Thread(target=subscribe, args=(t, )).start()


if cmd == 'ping':
    ping()
