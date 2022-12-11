import socket
from threading import Thread
import time
import argparse

HOST = "127.0.0.1"
PORT = 1373
BUFFER = 1024


parser = argparse.ArgumentParser()
# parser.add_argument("host")
# parser.add_argument("port")
parser.add_argument("cmd")

args, unknownargs = parser.parse_known_args()


# HOST = args.host
# PORT = int(args.port)
cmd = args.cmd


def ping():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        s.sendall(str.encode(f"Ping"))

        s.settimeout(10)
        try:
            data = s.recv(BUFFER).decode()
            if data == "Pong":
                print("Pong Recived")
            else:
                raise Exception()
        except:
            print("no pong :( ")


def publish(topic, message):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        s.sendall(str.encode(f"Publish-{topic}-{message}"))

        s.settimeout(10)
        try:
            data = s.recv(BUFFER).decode()
            if data == "PubAck":
                print("your message published successfully")
            else:
                raise Exception()
        except:
            print("your message publishing failed")


def subscribe(topic):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        s.sendall(str.encode(f"Subscribe-{topic}"))

        s.settimeout(10)
        try:
            data = s.recv(BUFFER).decode()
            if data == "SubAck":
                print(f"{topic} <- subscribed successfully")
                s.settimeout(None)
                while True:
                    data = s.recv(BUFFER)
                    if not data:
                        break
                    data = data.decode()
                    data = data.split('-')
                    if data[0] == "Message":
                        msg = "-".join(data[1:], )
                        print(f"[{topic}] : '{msg}' ")
                    if data[0] == "Ping":
                        s.sendall(b"Pong")

            else:
                raise Exception()
        except:
            print(f"{topic} <- subscribing failed")
            exit(-1)


if cmd == 'publish':
    topic, msg = unknownargs
    publish(topic, msg)

if cmd == 'subscribe':
    for t in unknownargs:
        Thread(target=subscribe, args=(t, )).start()


if cmd == 'ping':
    ping()
