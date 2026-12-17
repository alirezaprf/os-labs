# Operating systems labs

[![Tests](https://github.com/alirezaprf/os-labs/actions/workflows/test.yml/badge.svg)](https://github.com/alirezaprf/os-labs/actions/workflows/test.yml)
[![License](https://img.shields.io/badge/license-MIT-087f70)](LICENSE)

Three experiments from my **Operating Systems course at Amirkabir University of Technology**, originally written between December 2022 and January 2023. Each one has a result you can check.

| Experiment | What to look for | Implementation |
| --- | --- | --- |
| [CPU scheduling](#four-policies-twenty-ticks) | How can the same 20 ticks of work produce average waits from 4 to 10? | Python, deque |
| [Process coordination](#where-did-two-trials-go) | Do six processes agree with one process on all 25 histogram bins? | C11, `fork`, System V shared memory |
| [Publish and subscribe](#one-topic-two-listeners) | Can two listeners receive one message and ignore another topic? | Python, TCP, threads, events |

## Four policies, twenty ticks

![Timelines for FCFS, shortest job first, priority and Round Robin on a common 20-tick scale](docs/schedules.svg)

All jobs arrive at tick zero. P0, P1, P2 and P3 need 7, 3, 9 and 1 ticks respectively. A lower priority number runs first. Round Robin gives each job up to two ticks per turn.

| Policy | Mean wait | Mean turnaround | First job to finish |
| --- | ---: | ---: | --- |
| First come, first served | 9 | 14 | P0 at 7 |
| Shortest job first | 4 | 9 | P3 at 1 |
| Priority (1, 4, 2, 3) | 10 | 15 | P0 at 7 |
| Round Robin | 8.5 | 13.5 | P3 at 7 |

Run `python3 scheduler/main.py 4` for the full Round Robin trace. Omit the argument for the interactive menu. The [scheduler](scheduler/main.py) also works on Windows with `python`.

In the original version, P3 used one tick but the clock advanced by two. Each of the four odd bursts wasted a tick, so the trace ended at 24. The revised queue stores remaining work separately and charges only the time each job actually runs.

## Where did two trials go?

A single random walk takes twelve steps. Repeat that 500,000 times and count the end positions. The original C program divided the work equally across six children. Integer division assigned 83,333 walks to each, leaving **two trials unassigned** even before considering concurrent writes.

```mermaid
flowchart LR
    A["Parent creates shared memory"] --> B["Fork six children"]
    B --> C["Workers 0–1<br/>83,334 walks each"]
    B --> D["Workers 2–5<br/>83,333 walks each"]
    C --> E["One histogram row per child"]
    D --> E
    E --> F["Parent waits and sums rows"]
    F --> G["25 bins · 500,000 walks"]
```

The [serial](walk/serial.c) and [parallel](walk/concur.c) programs now share a deterministic [simulation kernel](walk/walk.h). That makes it possible to compare the entire output byte for byte. The original threshold gives positive steps a small advantage, so the distribution leans slightly right.

```bash
make
./build/serial > build/serial.csv
./build/concur > build/concur.csv
diff -u build/serial.csv build/concur.csv
```

An empty diff means every count matches. The test suite also checks the total and the impossible odd positions.

## One topic, two listeners

Start the [server](pubsub/server.py) in a terminal. Run the subscribe command in two other terminals, then publish from a fourth after both clients confirm their subscriptions.

```bash
python3 pubsub/server.py
python3 pubsub/client.py subscribe demo
python3 pubsub/client.py publish demo "tick-20"
```

Both subscribers should print `[demo] : 'tick-20'`. Try `python3 pubsub/client.py ping` for a separate liveness check. The broker binds to `127.0.0.1:1373`. Each listener holds just one pending message, so rapid updates can overwrite one another.

## Build and test

On Linux or Ubuntu under WSL, use Python 3.10+, Make and a C11 compiler with System V IPC support. The Python code uses only the standard library.

```bash
make test
```

The six [tests](tests/test_labs.py) exercise the algorithms, launch both C programs and run the socket clients against an ephemeral local port. The C tests require a Linux environment that allows shared memory and child processes.

## History

The first three commits preserve source snapshots dated [December 12, 2022](https://github.com/alirezaprf/os-labs/commit/70ea6c8) (sockets), [December 19, 2022](https://github.com/alirezaprf/os-labs/commit/c2fd3d6) (processes) and [January 2, 2023](https://github.com/alirezaprf/os-labs/commit/dfb994a) (scheduling). These dates come from the original files. The later revision adds corrected accounting, deterministic checks, socket framing and the test suite.

[Design and trade-offs](docs/design.md) · [MIT license](LICENSE)
