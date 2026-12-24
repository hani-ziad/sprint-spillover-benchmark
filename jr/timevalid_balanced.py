"""RQ1 and RQ4 on other thresholds of the serious-spillover label (20%, 50%, and the balanced median label),
time-valid protocol (24 Dec 2026, after an outside review).

The paper's serious-spillover label (carry ratio of at least 30%) is positive for 80% of TAWOS and 88% of Red Hat
sprints. The balanced label is positive when a sprint's carry ratio is above the median of the cohort's training
sprints (jr/data.py, label_serious_spillover_median), so about half the sprints are positive. This script repeats
the two planning-time comparisons on it under the protocol of jr/timevalid_main.py (gradient boosting, same test
quarters, 10,000 project resamples). It is a sensitivity check outside the paper's family of twelve: intervals are
unadjusted. Fixed before the run: the label (already in the frames), the two comparisons, the protocol.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_balanced
    JR_TAWOS_DIR=data/raw/redhat    JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_balanced
Writes results/<cohort>/tv_balanced.csv.
"""
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd

import jr
from jr import run
from jr.data import SENSITIVITY
from jr.run import PLAN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.within import boot_diff, per_project
from jr import within as _w
from phase2.data import population


def main():
    run.N_BOOT = 10_000
    _w.N_BOOT = 10_000
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    rows = []
    for o in ("serious_spillover_20", "serious_spillover_50", "serious_spillover_median"):
        pop, y = SENSITIVITY[o]
        fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, _, _, tv = roll(fr, y, PLAN_SETS, "split_nonempty")
        for rq, a, b in (("RQ1", "strict+new", "strict"), ("RQ4", "strict+new", "scope")):
            name = f"tvbal_{o}_{rq}"
            r = dict(rq=rq, outcome=o, comparison=f"{a} - {b}", n=len(te), positive_rate=float(te[y].mean()),
                     auc_a=safe_auc(te[y], tv[a]), auc_b=safe_auc(te[y], tv[b]))
            r["delta"], r["lo"], r["hi"] = cluster_diff(te, y, tv[a], tv[b], np.random.default_rng(zlib.crc32(name.encode())))
            r["p"] = cluster_diff.last_p
            pa, pb = per_project(te, y, tv[a]), per_project(te, y, tv[b])
            r["w_delta"], r["w_lo"], r["w_hi"], r["projects"] = boot_diff(pa, pb, name + "w")
            rows.append(r); print(o, rq, round(r["delta"], 3), round(r["lo"], 3), round(r["hi"], 3), flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(jr.RESULTS / "tv_balanced.csv", index=False)
    print(d.round(3).to_string())



def base():
    """Share of positive test sprints for the main 30% label on the same time-valid test set (for the table's main row)."""
    from jr.data import OUTCOMES
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    pop, y = OUTCOMES["serious_spillover"]
    fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
    te = roll(fr, y, {"scope": PLAN_SETS["scope"]}, "split_nonempty")[0]
    pd.DataFrame([dict(outcome="serious_spillover", n=len(te), positive_rate=float(te[y].mean()))]).to_csv(jr.RESULTS / "tv_balanced_base.csv", index=False)
    print(len(te), float(te[y].mean()))

if __name__ == "__main__":
    import sys
    base() if "base" in sys.argv else main()
