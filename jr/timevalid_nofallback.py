"""The twelve main comparisons on test sprints whose committed issues need no fallback (18 Dec 2026).

Same models and time-valid protocol as jr/timevalid_main.py (models are fitted on all eligible training sprints);
only the scored test sprints change: those where every committed issue has a recorded sprint history, a recorded
story-point history where it has an estimate, and a recorded resolution event where it has a resolution date
(jr/fallbacks.py). 2,000 project resamples, unadjusted intervals. Restricting changes the population, so this is a
sensitivity analysis, not a second test.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_nofallback      (and data/raw/redhat)
Writes results/<cohort>/tv_nofallback.csv.
"""
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd

import jr
from jr.data import OUTCOMES
from jr.run import IN_SETS, PLAN_SETS, cluster_diff
from jr.timevalid import known, roll
from phase2.data import population

OUT = ("spillover", "serious_spillover")


def main():
    fb = pd.read_csv(jr.RESULTS / "fallbacks.csv")
    free = set(fb[fb.fb_any == 0].sprint_id)
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ctx_num, ctx_proj = PLAN_SETS["strict+new"]
    wk = [x for x in IN_SETS["worki"][0] if x not in ctx_num]
    in_sets = {"ours": IN_SETS["ours"], "ctx+worki": (list(ctx_num) + wk, ctx_proj), "choet": IN_SETS["choet"]}
    rows = []

    def add(rq, o, cp, te, tv, y, a, b):
        sub = te[te.sprint_id.isin(free)]
        name = f"tvfree_{rq}_{o}_{cp}"
        r = dict(rq=rq, outcome=o, checkpoint=cp, comparison=f"{a} - {b}", n_all=len(te), n=len(sub), projects=sub.project.nunique(),
                 positives=int(sub[y].sum()))
        if sub[y].nunique() == 2:
            r["delta"], r["lo"], r["hi"] = cluster_diff(sub, y, tv[a].loc[sub.index], tv[b].loc[sub.index], np.random.default_rng(zlib.crc32(name.encode())))
        rows.append(r); print(rq, o, cp, r.get("n"), round(r.get("delta", float("nan")), 3), round(r.get("lo", float("nan")), 3), flush=True)

    for o in OUT:
        pop, y = OUTCOMES[o]
        fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, n_all, pap, tv = roll(fr, y, PLAN_SETS, "split_nonempty")
        add("RQ1", o, np.nan, te, tv, y, "strict+new", "strict")
        add("RQ4", o, np.nan, te, tv, y, "strict+new", "scope")
    for o in OUT:
        y = OUTCOMES[o][1]
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, in_sets, "split_nonempty")
            add("RQ2", o, cp, te, tv, y, "ours", "ctx+worki")
            add("RQ3", o, cp, te, tv, y, "ours", "choet")
    pd.DataFrame(rows).sort_values(["rq", "outcome", "checkpoint"], ascending=[True, False, True]).to_csv(jr.RESULTS / "tv_nofallback.csv", index=False)


if __name__ == "__main__":
    main()
