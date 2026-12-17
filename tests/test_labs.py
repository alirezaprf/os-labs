import csv
import subprocess
import sys
import unittest
from contextlib import ExitStack
from pathlib import Path
from queue import Queue
from threading import Thread

from scheduler.main import Job, example, round_robin, schedule


class SchedulerTests(unittest.TestCase):
    def test_four_policies(self):
        for mode, wait in enumerate([9, 4, 10, 8.5], start=1):
            with self.subTest(mode=mode):
                jobs = example()
                trace = schedule(jobs, mode)
                self.assertEqual(trace[-1][2], 20)
                self.assertEqual(sum(j.wt for j in jobs) / 4, wait)
                self.assertEqual(sum(j.tt for j in jobs) / 4, wait + 5)
                for j in jobs:
                    self.assertEqual(sum(b - a for pid, a, b in trace if pid == j.pid), j.bt)

    def test_round_robin_completion_times(self):
        jobs = example()
        round_robin(jobs)
        self.assertEqual([j.tt for j in jobs], [17, 10, 20, 7])
        self.assertEqual([j.bt for j in jobs], [7, 3, 9, 1])

    def test_exact_and_partial_quantum(self):
        jobs = [Job(0, 2, 1), Job(1, 1, 1)]
        self.assertEqual(round_robin(jobs), [(0, 0, 2), (1, 2, 3)])
        with self.assertRaises(ValueError):
            round_robin(jobs, 0)


class WalkTests(unittest.TestCase):
    def run_walk(self, name):
        data = subprocess.check_output([Path("build") / name], text=True, timeout=15)
        return [(int(row["position"]), int(row["count"]))
                for row in csv.DictReader(data.splitlines())]

    def test_count_and_parity(self):
        bins = self.run_walk("concur")
        self.assertEqual([x for x, _ in bins], list(range(-12, 13)))
        self.assertEqual(sum(n for _, n in bins), 500000)
        self.assertTrue(all(n == 0 for x, n in bins if x % 2))

    def test_repeatable_match(self):
        serial = self.run_walk("serial")
        for _ in range(3):
            self.assertEqual(self.run_walk("concur"), serial)


class SocketTests(unittest.TestCase):
    def test_loopback(self):
        with ExitStack() as stack:
            def start(script, *args):
                proc = stack.enter_context(subprocess.Popen(
                    [sys.executable, "-u", "pubsub/" + script, *args],
                    stdout=subprocess.PIPE, text=True))
                stack.callback(proc.terminate)
                lines = Queue()
                def read():
                    for line in proc.stdout:
                        lines.put(line.strip())
                Thread(target=read, daemon=True).start()
                return lambda: lines.get(timeout=8)

            server = start("server.py", "--port", "0")
            port = server().split()[-1]
            def client(*args):
                return start("client.py", "--port", port, *args)

            self.assertEqual(client("ping")(), "Pong received")
            subscribers = [client("subscribe", "demo") for _ in range(2)]
            for read in subscribers:
                self.assertIn("subscribed successfully", read())
            self.assertIn("successfully", client("publish", "other", "skip")())
            self.assertIn("successfully", client("publish", "demo", "tick-20")())
            for read in subscribers:
                self.assertEqual(read(), "[demo] : 'tick-20'")
