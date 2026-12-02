"""Timing and firing-order sweep of a hazard run.

A repair verified on one hazard run may only work for that run's timing: a
guard such as `home_mode != night` on a 23:00 rule is checked at 23:00, so it
does not help when the mode changes later. The sweep derives variants of every
hazard run and asks whether the hazard can still occur in any of them:

  * event shift   every external event of the run is moved, one at a time, to
                  each point of a grid over the run's window;
  * late change   every boolean/categorical context variable that the run
                  starts at a value read by the rules is instead started at
                  each other value and switched to the run's value at each
                  grid point;
  * firing order  the rules of the case (and any rule a repair added) are
                  simulated in every order, since a real hub gives no
                  guaranteed order for rules triggered in the same step.

A variant counts only if the hazard occurs in it on the *original* rules (in
the same order) and vanishes when any required rule of the case is removed
(the same isolation test as the spec's own hazard runs): the sweep explores
situations in which the labelled conflict really happens because of the rules,
and a repair must remove it in all of them.

Limits: numeric starting values (a room that is already hot) are not varied,
and a repair that exploits the abstract dependency model itself (an effect
that ends at once in the model but lingers in reality) cannot be found by
varying timing.
"""

from __future__ import annotations

from itertools import permutations

from .schema import Scenario
from .simulate import check

MAX_GRID = 24


def _hhmm(m: int) -> str:
    m %= 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def _min(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _grid(run: dict) -> list[str]:
    start, n = _min(run["start"]), int(run["minutes"])
    step = max(1, n // MAX_GRID)
    return [_hhmm(start + k) for k in range(1, n, step)]


def _rule_refs(scenario: Scenario, rule_ids: list[str]) -> set[str]:
    refs = set()
    for r in scenario.rules:
        if r.id in rule_ids:
            if r.trigger.ref:
                refs.add(r.trigger.ref)
            refs |= {c.ref for c in r.conditions if c.ref}
    return refs


def timing_variants(scenario: Scenario, run: dict, rule_ids: list[str]) -> list[tuple[str, dict]]:
    """(description, run) pairs: event shifts and late changes of context variables."""
    out = []
    events = run.get("events") or []
    for i, ev in enumerate(events):
        for t in _grid(run):
            if t == ev["at"]:
                continue
            evs = [dict(e) for e in events]
            evs[i] = {**ev, "at": t}
            evs.sort(key=lambda e: (_min(e["at"]) - _min(run["start"])) % 1440)
            what = ", ".join(f"{k}={v}" for k, v in ev["set"].items())
            out.append((f"{what} at {t} instead of {ev['at']}", {**run, "events": evs}))
    env = {e.id: e for e in scenario.environment}
    refs = _rule_refs(scenario, rule_ids)
    for ref, val in (run.get("init") or {}).items():
        e = env.get(ref)
        if e is None or ref not in refs or e.kind == "numeric":
            continue
        alts = [not _bool(val)] if e.kind == "boolean" else [v for v in e.values if str(v).lower() != str(val).lower()]
        for alt in alts:
            for t in _grid(run):
                init = {**run["init"], ref: alt}
                evs = sorted([*(run.get("events") or []), {"at": t, "set": {ref: val}}],
                             key=lambda e: (_min(e["at"]) - _min(run["start"])) % 1440)
                out.append((f"{ref} starts {alt}, becomes {val} at {t}", {**run, "init": init, "events": evs}))
    return out


def _bool(v) -> bool:
    return v if isinstance(v, bool) else str(v).strip().lower() == "true"


def _ordered(scenario: Scenario, order: tuple[str, ...]) -> Scenario:
    by = {r.id: r for r in scenario.rules}
    return scenario.model_copy(update={"rules": [by[i] for i in order]})


def sweep_hazard(original: Scenario, repaired: Scenario, run: dict, dyn: dict,
                 case_rules: list[str], added: list[str] | None = None, requires: list[str] | None = None) -> dict:
    """original/repaired must already be scoped to the case rules (+ added rules).

    Returns n_valid (variants in which the hazard occurs on the original rules),
    n_fail (of those, variants in which it still occurs after the repair) and
    up to three examples."""
    added = added or []
    orig_ids = [r.id for r in original.rules]
    rep_ids = [r.id for r in repaired.rules]
    variants = [("as specified", run)] + timing_variants(repaired, run, rep_ids)
    n_valid = n_fail = 0
    examples: list[str] = []
    requires = requires or case_rules
    for desc, v in variants:
        caused = None
        for order in permutations(orig_ids):
            if not check(_ordered(original, order), v, dyn)[0]:
                continue
            if caused is None:  # does the hazard come from the rules, not from the initial state?
                caused = all(not check(_ordered(original, tuple(i for i in orig_ids if i != rid)), v, dyn)[0]
                             for rid in requires)
            if not caused:
                break
            n_valid += 1
            # added rules are tried before and after the case rules
            rep_orders = {tuple(a + list(order) + b) for a, b in ((added, []), ([], added))} if added else {order}
            if any(check(_ordered(repaired, o), v, dyn)[0] for o in rep_orders if set(o) == set(rep_ids)):
                n_fail += 1
                if len(examples) < 3:
                    examples.append(desc + ("" if order == tuple(orig_ids) else f" (order {' '.join(order)})"))
    return dict(n_valid=n_valid, n_fail=n_fail, examples=examples)
