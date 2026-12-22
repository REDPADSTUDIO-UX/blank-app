"""Offline design check only. No provider adapter, credentials or launch path."""
from dataclasses import dataclass, replace
from itertools import product

GATES = ("owner", "credit", "app", "image", "sdk", "single_send",
         "cleanup", "deadline", "isolation_plan", "limits")
EVENTS = ("reserve", "send", "ack", "lost_reply", "restart", "cancel",
          "controller_lost", "lease_expired", "deadline", "exit",
          "provider_stopped", "tree_empty", "evidence_missing")


@dataclass(frozen=True)
class State:
    phase: str = "fresh"
    sends: int = 0
    stopped: bool = False
    empty: bool = False
    failed: bool = False


def ready(evidence):
    return set(evidence) == set(GATES) and all(evidence[k] is True for k in GATES)


def transition(s, event, allow):
    # Abstract atomic ledger transitions, not a durable storage implementation.
    if s.phase in ("closed", "blocked"):
        return s
    if not allow:
        s = replace(s, phase="draining" if s.sends else "blocked", failed=True)
        if event not in ("provider_stopped", "tree_empty") or not s.sends:
            return s
    if event == "reserve" and s.phase == "fresh":
        return replace(s, phase="reserved" if allow else "blocked")
    if event == "send" and s.phase == "reserved" and allow:
        return replace(s, phase="pending", sends=1)
    if event == "ack" and s.phase == "pending" and allow:
        return replace(s, phase="running")
    if event == "exit" and s.phase == "running":
        return replace(s, phase="draining")
    if s.phase == "draining" and event in ("provider_stopped", "tree_empty"):
        # Only externally verified, fresh, same-run records qualify as events.
        s = replace(s, stopped=s.stopped or event == "provider_stopped",
                    empty=s.empty or event == "tree_empty")
        return replace(s, phase="closed") if s.stopped and s.empty else s
    if event in ("lost_reply", "restart", "cancel", "controller_lost",
                              "lease_expired", "deadline", "evidence_missing"):
        return replace(s, phase="draining" if s.sends else "blocked", failed=True)
    return s


def check(condition):
    if not condition:
        raise RuntimeError("design invariant violated")


if __name__ == "__main__":
    for bits in product((False, True), repeat=len(GATES)):
        check(ready(dict(zip(GATES, bits))) == all(bits))
    for bad in (None, 1, "yes", False):
        for key in GATES:
            gates = dict.fromkeys(GATES, True)
            gates.pop(key)
            check(not ready(gates))
            gates[key] = bad
            check(not ready(gates))
    seen, todo, edges = {State()}, [State()], 0
    while todo:
        s = todo.pop()
        for event, permit in product(EVENTS, (True, False)):
            n = transition(s, event, permit)
            edges += 1
            if not permit and s.phase not in ("closed", "blocked"):
                check(n.failed and n.phase in ("blocked", "draining", "closed"))
            if s.phase in ("blocked", "closed"):
                check(s == n)
            check(s.sends <= n.sends <= 1)
            check(not s.failed or n.failed)
            if n.sends > s.sends:
                check(permit and event == "send" and s.phase == "reserved")
            if s.phase in ("draining", "closed", "blocked"):
                check(n.phase in ("draining", "closed", "blocked"))
            if n.phase == "closed":
                check(n.stopped and n.empty and n.sends == 1)
            if n not in seen:
                seen.add(n)
                todo.append(n)
    check(any(s.phase == "closed" and not s.failed for s in seen))
    check(any(s.phase == "draining" and s.failed for s in seen))
    print("Offline only:", 2 ** len(GATES), "gate combinations,", len(seen),
          "states,", edges, "edges. No live acceptance.")
