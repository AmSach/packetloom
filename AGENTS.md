# PacketLoom

- Pure Python 3.8+ with no runtime dependencies.
- `packetloom.py` is the single public implementation and JSON CLI.
- Routes are earliest-arrival paths over directed contact windows; waiting is allowed, repeated nodes are rejected, and inputs return `success`/`error` dictionaries.
- Keep the project small and testable. Add capacity, deadlines, or incremental scheduling only with focused tests.
