# Design notes

## The clock is part of the result

The [scheduler](../scheduler/main.py) assumes simultaneous arrivals, one CPU, zero context-switch cost and no blocking I/O. For this workload, turnaround equals completion time. Waiting time is completion time minus the original burst.

Round Robin stores pairs of job and remaining work. Each dispatch records a half-open interval from the current tick to the next tick. Only unfinished jobs return to the queue. In particular, a job that uses exactly one quantum finishes without a zero-length visit.

| Job | Burst | Completion | Wait |
| --- | ---: | ---: | ---: |
| P0 | 7 | 17 | 10 |
| P1 | 3 | 10 | 7 |
| P2 | 9 | 20 | 11 |
| P3 | 1 | 7 | 6 |

The mean wait is 34 / 4 = 8.5. Dividing by the number of dispatches would give longer jobs extra influence. Shortest job first wins on mean wait for this input. Round Robin gives all four jobs CPU time by tick 6.

## Process ownership and cleanup

The original program seeded the random generator before calling `fork`. Children inherited the same state and could generate duplicate walks. They also incremented the same counters. Two processes could read the same old count and both write the same new count.

The revised [process driver](../walk/concur.c) attaches a zero-filled shared segment before forking. Each child inherits the mapping, takes one row and writes only to that row. The parent checks every child with `waitpid` before it reads any counts. No counter lock is needed because the workers have disjoint destinations.

The parent marks the segment for removal immediately after attaching. Linux keeps it alive while the processes are attached. A child exits with `_exit`, and the parent detaches after reduction. If a fork or child fails, the parent reaps the children that started and returns failure without printing a partial histogram.

### Comparing the programs

Both executables assign the same xorshift32 stream to the same worker index. The serial executable runs those six streams in order. The parallel executable can finish them in any order. Summing integer counts gives the same answer either way.

The original step rule increments the position for residues 49 through 100 and decrements it for 0 through 48. That gives 52 positive residues out of 101. Twelve steps can only end at an even position from −12 through 12. The output retains all 25 bins so a nonzero odd bin would be visible.

This experiment checks correctness. The fixed streams support repeatability and the workload includes process startup costs. The tests make no speedup claim.

## A subscriber's lifetime

```mermaid
sequenceDiagram
    participant S as Subscriber
    participant B as Broker
    participant P as Publisher
    S->>B: Subscribe-demo
    B->>B: Register one event for this topic
    B-->>S: SubAck
    B->>S: Ping
    S-->>B: Pong
    P->>B: Publish-demo-tick-20
    B->>B: Set the event for each listener
    B-->>P: PubAck
    B-->>S: Message-tick-20
```

The registry lock protects membership changes. Publishing copies the current listeners under that lock and wakes them outside it. Acknowledgment means the broker accepted a publication. The listener thread may send before or after the acknowledgment.

Each initial command uses one newline-terminated UTF-8 frame of at most 1,024 bytes. Subscription acknowledgments, heartbeat prompts and delivered messages also use line boundaries so the client can distinguish adjacent writes. Use the matching client and server from the same revision.

The heartbeat checks every ten seconds and closes the socket after three failures. A disconnected subscriber can remain registered until that check runs. Each event stores a single message, with no persistence, replay or delivery guarantee. This is a loopback demonstration.

[Return to the labs](../README.md)
