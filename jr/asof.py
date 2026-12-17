"""Issue resolution state as of a given time (17 Dec 2026, after external review).

The frames used the export's last resolution date to decide whether an issue was resolved before a sprint
started, by a checkpoint or by the planned end. An issue resolved in time and reopened later then looks
unresolved at that time: hindsight in the committed set, the progress counts, the labels and the history
features built from them. By default (since 18 Dec 2026) the three tests use the replayed resolution history instead
(data/raw/<cohort>/tawos_resolution_log.csv, made by data_export/03_resolution_log.sql): the state at time t
is the state set by the last resolution event at or before t. Issues with no resolution event keep the
export rule, as do raw folders with no resolution log (the eight-project extract, the outside projects).
JR_ASOF=0 reproduces the export rule exactly; results made that way are kept in results/*_export.
"""
from __future__ import annotations

import bisect
import os
from pathlib import Path

import pandas as pd

ON = os.environ.get("JR_ASOF", "1") == "1"
_EV: dict | None = None
_RAW = None
STATS = {"issues_with_log": 0, "calls_log": 0, "calls_export": 0}


def load(raw: Path) -> None:
    global _EV, _RAW
    _RAW = str(raw)
    _EV = None
    f = Path(raw) / "tawos_resolution_log.csv"
    if not ON or not f.exists():
        _EV = {}
        return
    log = pd.read_csv(f, header=None, names=["issue", "field", "frm", "to", "t"],
                      dtype={"frm": str, "to": str}, keep_default_na=False)
    log = log[pd.to_numeric(log["issue"], errors="coerce").notna()].copy()
    log["issue"] = log["issue"].astype(int)
    log["t"] = pd.to_datetime(log["t"], errors="coerce")
    log = log.dropna(subset=["t"]).sort_values(["issue", "t"], kind="stable")
    ok = lambda s: (s.str.strip() != "") & (s.str.upper() != "NULL")
    log["state"], log["before"] = ok(log["to"]), ok(log["frm"])
    _EV = {int(k): ([x.value for x in g["t"]], list(g["state"]), bool(g["before"].iloc[0])) for k, g in log.groupby("issue")}
    STATS["issues_with_log"] = len(_EV)


def _state(issue_id, t_ns, strict):
    """Resolved state from the log at t (strict: just before t). None if the issue has no resolution event."""
    if _EV is None:  # not loaded yet: use the cohort's raw folder
        import jr
        load(jr.RAW)
    try:
        e = _EV.get(int(issue_id))
    except (TypeError, ValueError):
        return None
    if e is None:
        return None
    ts, st, before = e
    k = bisect.bisect_left(ts, t_ns) if strict else bisect.bisect_right(ts, t_ns)
    return bool(st[k - 1]) if k else before


def before(issue_id, resolved_ns, t_ns) -> bool:
    """Was the issue resolved strictly before t?  Export rule: resolved < t."""
    s = _state(issue_id, t_ns, True) if ON else None
    if s is None:
        STATS["calls_export"] += 1
        return resolved_ns is not None and resolved_ns < t_ns
    STATS["calls_log"] += 1
    return s


def by(issue_id, resolved_ns, t_ns) -> bool:
    """Was the issue resolved at t?  Export rule: resolved <= t."""
    s = _state(issue_id, t_ns, False) if ON else None
    if s is None:
        STATS["calls_export"] += 1
        return resolved_ns is not None and resolved_ns <= t_ns
    STATS["calls_log"] += 1
    return s
