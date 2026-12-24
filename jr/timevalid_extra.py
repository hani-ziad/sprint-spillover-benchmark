"""Two checks added on 24 Dec 2026 after the second outside review. Both use the time-valid protocol of
jr/timevalid_main.py (10,000 project resamples) and neither is part of the family of twelve.

  median   the in-sprint comparisons (RQ2, RQ3 at 25% and 50%) on the label "carry ratio above the training
           median" (label_serious_spillover_median). With RQ1 and RQ4 from jr/timevalid_balanced.py this gives
           all main comparisons for serious spillover on a label that is not dominated by positives.
           -> results/<cohort>/tv_median.csv
  noest    RQ1 without the two features that need story points (unestimated and re-estimated shares). The Red Hat
           projects were kept only if at least half of their sprint issues carry story points, which could favour
           those two features. strict+2 = strict + carried-in share + median issue age.
           -> results/<cohort>/tv_noest.csv

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_extra median|noest
    JR_TAWOS_DIR=data/raw/redhat    JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_extra median|noest
"""
from __future__ import annotations

import sys
import zlib

import numpy as np
import pandas as pd

import jr
from jr import run
from jr.data import NEW_FEATURES, OUTCOMES
from jr.run import IN_SETS, PLAN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.within import boot_diff, per_project
from jr import within as _w
from phase2.data import population

EST = ["unestimated_share", "reestimated_share"]


def row(tag, rq, o, cp, te, tv, y, a, b):
    name = f"{tag}_{rq}_{o}_{cp}"
    r = dict(rq=rq, outcome=o, checkpoint=cp, comparison=f"{a} - {b}", n=len(te), positive_rate=float(te[y].mean()),
             auc_a=safe_auc(te[y], tv[a]), auc_b=safe_auc(te[y], tv[b]))
    r["delta"], r["lo"], r["hi"] = cluster_diff(te, y, tv[a], tv[b], np.random.default_rng(zlib.crc32(name.encode())))
    r["p"] = cluster_diff.last_p
    r["w_delta"], r["w_lo"], r["w_hi"], r["projects"] = boot_diff(per_project(te, y, tv[a]), per_project(te, y, tv[b]), name + "w")
    print(rq, o, cp, r["comparison"], round(r["delta"], 3), round(r["lo"], 3), round(r["hi"], 3), flush=True)
    return r


def median():
    y = "label_serious_spillover_median"
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ctx_num, ctx_proj = PLAN_SETS["strict+new"]
    wk = [x for x in IN_SETS["worki"][0] if x not in ctx_num]
    in_sets = {"ours": IN_SETS["ours"], "ctx+worki": (list(ctx_num) + wk, ctx_proj), "choet": IN_SETS["choet"]}
    rows = []
    for cp in (0.25, 0.5):
        fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, _, _, tv = roll(fr, y, in_sets, "split_nonempty")
        rows.append(row("tvmed", "RQ2", "serious_spillover_median", cp, te, tv, y, "ours", "ctx+worki"))
        rows.append(row("tvmed", "RQ3", "serious_spillover_median", cp, te, tv, y, "ours", "choet"))
    pd.DataFrame(rows).to_csv(jr.RESULTS / "tv_median.csv", index=False)


def noest():
    assert all(e in NEW_FEATURES for e in EST), NEW_FEATURES
    num, proj = PLAN_SETS["strict"]
    two = [x for x in NEW_FEATURES if x not in EST]
    sets = {"strict": PLAN_SETS["strict"], "strict+2": (list(num) + two, proj), "strict+new": PLAN_SETS["strict+new"]}
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    rows = []
    for o in ("spillover", "serious_spillover"):
        pop, y = OUTCOMES[o]
        fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, _, _, tv = roll(fr, y, sets, "split_nonempty")
        rows.append(row("tvnoest", "RQ1", o, np.nan, te, tv, y, "strict+2", "strict"))
        rows.append(row("tvnoest", "RQ1", o, np.nan, te, tv, y, "strict+new", "strict+2"))
    pd.DataFrame(rows).to_csv(jr.RESULTS / "tv_noest.csv", index=False)


if __name__ == "__main__":
    run.N_BOOT = 10_000
    _w.N_BOOT = 10_000
    {"median": median, "noest": noest}[sys.argv[1]]()
