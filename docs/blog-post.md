# PacketLoom: routing when the network is only available sometimes

Traditional shortest-path demos quietly assume that an edge is available whenever a packet needs it. That assumption fails for satellite passes, drone relays, disaster-response radios, and sleeping IoT nodes.

I built PacketLoom as a small, zero-dependency Python planner for this exact gap. It models links as scheduled contact windows. The route planner can wait at an intermediate node, then chooses the path that delivers the packet earliest rather than the path with the fewest hops.

```python
from packetloom import Contact, earliest_route

contacts = [
    Contact("ground", "drone", 5, 6),
    Contact("drone", "base", 12, 14, latency=2),
]
print(earliest_route(contacts, "ground", "base"))
```

The implementation intentionally stays boring: dataclasses, validation, a bounded search, and JSON output for shell pipelines. That makes it useful as a testable core for a real scheduler without hiding assumptions inside a large framework.

The important design choice is treating time as part of the graph state. A link is usable only when its start is after the packet's current arrival time. Once a contact is selected, the packet arrives at the contact end plus its latency. This captures store-and-forward behaviour with only a few fields.

PacketLoom does not pretend to solve congestion, radio reliability, or security. It solves one narrow problem cleanly: given known contact windows, when can a packet arrive, and which contacts carry it?

The project is open source and includes tests for waiting, missing routes, same-node delivery, and malformed inputs. Feedback is welcome on the next useful extension: contact capacity, deadline-aware routing, or an incremental planner for changing schedules.

Cross-post targets: DEV.to, Hashnode, Medium, and Substack.
