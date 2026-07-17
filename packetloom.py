#!/usr/bin/env python3
"""Deterministic packet scheduling for intermittent edge links."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Contact:
    """A directed link contact window."""

    source: str
    target: str
    start: int
    end: int
    latency: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.source, str) or not self.source:
            raise ValueError("source must be a non-empty string")
        if not isinstance(self.target, str) or not self.target:
            raise ValueError("target must be a non-empty string")
        if self.start < 0 or self.end <= self.start:
            raise ValueError("contact must have 0 <= start < end")
        if self.latency < 0:
            raise ValueError("latency must be non-negative")


@dataclass(frozen=True)
class Route:
    """An earliest-arrival route through scheduled contacts."""

    nodes: Tuple[str, ...]
    contacts: Tuple[Contact, ...]
    arrival: int


def earliest_route(
    contacts: Iterable[Contact],
    source: str,
    target: str,
    departure: int = 0,
    max_hops: int = 64,
) -> Dict[str, Any]:
    """Find the earliest-arrival route using store-and-forward contacts.

    Args:
        contacts: Directed contact windows.
        source: Starting node.
        target: Destination node.
        departure: Earliest time at which the packet may leave.
        max_hops: Maximum route length used to prevent pathological cycles.

    Returns:
        A dictionary with ``success`` and either a route result or ``error``.

    Raises:
        ValueError: If inputs are malformed.

    Example:
        >>> earliest_route([Contact("a", "b", 2, 4)], "a", "b", 0)["result"]["arrival"]
        2
    """
    try:
        if not isinstance(source, str) or not source:
            raise ValueError("source must be a non-empty string")
        if not isinstance(target, str) or not target:
            raise ValueError("target must be a non-empty string")
        if not isinstance(departure, int) or departure < 0:
            raise ValueError("departure must be a non-negative integer")
        if not isinstance(max_hops, int) or max_hops < 1:
            raise ValueError("max_hops must be a positive integer")
        contact_list = list(contacts)
        if any(not isinstance(contact, Contact) for contact in contact_list):
            raise ValueError("contacts must contain Contact values")
        if source == target:
            return {"success": True, "result": {"nodes": [source], "contacts": [], "arrival": departure}}

        best: Dict[str, Tuple[int, Tuple[str, ...], Tuple[Contact, ...]]] = {
            source: (departure, (source,), ())
        }
        frontier: List[str] = [source]
        for _ in range(max_hops):
            changed = False
            for node in list(frontier):
                current_time, nodes, used = best[node]
                for contact in contact_list:
                    if contact.source != node or contact.target in nodes:
                        continue
                    if contact.start < current_time or contact.target in best and best[contact.target][0] <= contact.end + contact.latency:
                        continue
                    candidate = (contact.end + contact.latency, nodes + (contact.target,), used + (contact,))
                    best[contact.target] = candidate
                    frontier.append(contact.target)
                    changed = True
            if not changed:
                break
        if target not in best:
            return {"success": False, "error": f"no route from {source!r} to {target!r}"}
        arrival, nodes, used = best[target]
        result = {"nodes": list(nodes), "contacts": [contact.__dict__ for contact in used], "arrival": arrival}
        return {"success": True, "result": result}
    except (TypeError, ValueError) as exc:
        return {"success": False, "error": str(exc)}


def _load_payload(raw: str) -> Dict[str, Any]:
    """Parse and validate a JSON CLI payload."""
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("payload must be a JSON object")
        contacts = [Contact(**item) for item in data.get("contacts", [])]
        return {"contacts": contacts, "source": data["source"], "target": data["target"], "departure": data.get("departure", 0), "max_hops": data.get("max_hops", 64)}
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError(str(exc)) from exc


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the PacketLoom JSON CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", dest="payload", help="JSON object describing contacts and route query")
    args = parser.parse_args(argv)
    try:
        if not args.payload:
            parser.error("--json is required")
        payload = _load_payload(args.payload)
        print(json.dumps(earliest_route(**payload), sort_keys=True))
        return 0
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"success": False, "error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
