# PacketLoom

PacketLoom is a zero-dependency Python planner for **intermittent edge networks**: satellite passes, disaster-relief radios, drone relays, and battery-powered sensor links that are only available during scheduled contact windows.

Instead of pretending the network is always connected, it finds an earliest-arrival store-and-forward route. A packet may wait at a node until the next usable contact, and each contact can add propagation or processing latency.

## Quick start

```bash
python3 packetloom.py --json '{"source":"ground","target":"base","contacts":[{"source":"ground","target":"drone","start":5,"end":6},{"source":"drone","target":"base","start":12,"end":14,"latency":2}]}'
```

Output:

```json
{"result": {"arrival": 16, "contacts": [{"end": 6, "latency": 0, "source": "ground", "start": 5, "target": "drone"}, {"end": 14, "latency": 2, "source": "drone", "start": 12, "target": "base"}], "nodes": ["ground", "drone", "base"]}, "success": true}
```

Run tests:

```bash
python3 -m pytest -q
```

## Why it exists

Most shortest-path examples model a link as permanently available. That breaks for challenged networks: a route that is geographically short may miss its next contact and arrive hours later. PacketLoom keeps the model small and inspectable while making link timing a first-class constraint.

## Python API

```python
from packetloom import Contact, earliest_route

result = earliest_route(
    [Contact("sensor", "relay", 10, 11), Contact("relay", "hub", 20, 23)],
    "sensor",
    "hub",
)
```

Every public operation returns a consistent `{"success": bool, ...}` dictionary and validates malformed input rather than failing silently.

## Scope

This is a planning primitive, not a radio driver or a routing daemon. It does not claim delivery reliability, link capacity, congestion, or cryptographic identity. Those are deliberate extension points for real deployments.

## Licence

MIT
