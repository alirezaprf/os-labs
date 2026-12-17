from collections import deque


class Job:
    def __init__(self, pid, bt, prio):
        self.pid = pid
        self.bt = bt
        self.prio = prio
        self.wt = None
        self.tt = None


def calc(jobs):
    t = 0
    trace = []
    for j in jobs:
        j.wt = t
        t += j.bt
        j.tt = t
        trace.append((j.pid, j.wt, j.tt))
    return trace


def round_robin(jobs, quantum=2):
    if quantum <= 0:
        raise ValueError("The quantum must be positive")
    queue = deque((j, j.bt) for j in jobs)
    t = 0
    trace = []
    while queue:
        j, remaining = queue.popleft()
        duration = min(remaining, quantum)
        trace.append((j.pid, t, t + duration))
        t += duration
        remaining -= duration
        if remaining:
            queue.append((j, remaining))
        else:
            j.tt = t
            j.wt = t - j.bt
    return trace


def schedule(jobs, mode):
    if not jobs or any(j.bt <= 0 for j in jobs):
        raise ValueError("Expected jobs with positive bursts")
    if mode == 1:
        return calc(jobs)
    if mode == 2:
        return calc(sorted(jobs, key=lambda x: x.bt))
    if mode == 3:
        return calc(sorted(jobs, key=lambda x: x.prio))
    if mode == 4:
        return round_robin(jobs)
    raise ValueError("Choose a policy from 1 to 4")


def example():
    return [Job(0, 7, 1), Job(1, 3, 4), Job(2, 9, 2), Job(3, 1, 3)]


def job_print(jobs):
    print("job   burst   priority   wait   turnaround")
    for j in jobs:
        print(f"P{j.pid}    {j.bt:5}   {j.prio:8}   {j.wt:4}   {j.tt:10}")
    print("avg wait ", sum(j.wt for j in jobs) / len(jobs))
    print("avg total ", sum(j.tt for j in jobs) / len(jobs))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="All four jobs arrive at tick zero.")
    parser.add_argument("mode", nargs="?", type=int, choices=range(1, 5))
    args = parser.parse_args()
    mode = args.mode or int(input("1.FCFS\n2.Shortest\n3.priority\n4.roundrobin\n:"))
    jobs = example()
    trace = schedule(jobs, mode)
    print("0", *(f" P{pid} | {end}" for pid, start, end in trace))
    job_print(jobs)
