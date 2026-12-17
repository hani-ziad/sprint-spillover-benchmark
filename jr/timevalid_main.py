"""The primary display (18 Dec 2026, after external review): the twelve main comparisons under the
time-valid protocol, with matched arms, 10,000 project resamples and a Holm adjustment over the twelve.

  RQ1  planning   strict+new - strict        do the four new features add to scope and history?
  RQ2  in-sprint  ours - ctx+worki           same planning context in both arms: progress counts or burndown shape?
  RQ3  in-sprint  ours - choet               our full set against the iteration counts of earlier work
  RQ4  planning   strict+new - scope         history and the new features together against scope alone
each for spillover and serious spillover (RQ2 and RQ3 at 25% and 50%).

Protocol: jr/timevalid.py (same test sprints as the per-project split; training limited to sprints whose
planned end and closure came before the quarter of the test sprint). The per-project-split result on the
same sprints is kept beside it (columns s_*). This family was fixed after the reviews and before this script
was first run on the as-of frames; the earlier family of 22 on the per-project split stays in the supplement.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_main     TAWOS
    JR_TAWOS_DIR=data/raw/redhat    JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_main     Red Hat
Writes results/<cohort>/tv_main.csv.
"""
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd

import jr
from jr import run
from jr.data import OUTCOMES
from jr.run import IN_SETS, PLAN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.within import boot_diff, per_project
from jr import within as _w
from phase2.data import population

OUT = ("spillover", "serious_spillover")


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run_max = 0.0
    for r, i in enumerate(o):
        run_max = max(run_max, (m - r) * p[i]); adj[i] = min(1.0, run_max)
    return adj


def main():
    run.N_BOOT = 10_000
    _w.N_BOOT = 10_000
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ctx_num, ctx_proj = PLAN_SETS["strict+new"]
    wk = [x for x in IN_SETS["worki"][0] if x not in ctx_num]
    in_sets = {"ours": IN_SETS["ours"], "ctx+worki": (list(ctx_num) + wk, ctx_proj), "choet": IN_SETS["choet"]}
    rows = []

    def add(rq, stage, o, cp, te, n_all, pap, tv, y, a, b):
        name = f"tvmain_{rq}_{o}_{cp}"
        r = dict(rq=rq, stage=stage, outcome=o, checkpoint=cp, comparison=f"{a} - {b}", n=len(te), n_all=n_all,
                 auc_a=safe_auc(te[y], tv[a]), auc_b=safe_auc(te[y], tv[b]))
        r["delta"], r["lo"], r["hi"] = cluster_diff(te, y, tv[a], tv[b], np.random.default_rng(zlib.crc32(name.encode())))
        r["p"] = cluster_diff.last_p
        pa, pb = per_project(te, y, tv[a]), per_project(te, y, tv[b])
        r["w_delta"], r["w_lo"], r["w_hi"], r["projects"] = boot_diff(pa, pb, name + "w")
        r["s_delta"], r["s_lo"], r["s_hi"] = cluster_diff(te, y, pap[a], pap[b], np.random.default_rng(zlib.crc32((name + "s").encode())))
        r["s_p"] = cluster_diff.last_p
        rows.append(r); print(rq, o, cp, round(r["delta"], 3), round(r["lo"], 3), round(r["p"], 4), flush=True)

    for o in OUT:
        pop, y = OUTCOMES[o]
        fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, n_all, pap, tv = roll(fr, y, PLAN_SETS, "split_nonempty")
        add("RQ1", "planning", o, np.nan, te, n_all, pap, tv, y, "strict+new", "strict")
        add("RQ4", "planning", o, np.nan, te, n_all, pap, tv, y, "strict+new", "scope")
    for o in OUT:
        y = OUTCOMES[o][1]
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, in_sets, "split_nonempty")
            add("RQ2", "insprint", o, cp, te, n_all, pap, tv, y, "ours", "ctx+worki")
            add("RQ3", "insprint", o, cp, te, n_all, pap, tv, y, "ours", "choet")
    d = pd.DataFrame(rows).sort_values(["rq", "outcome", "checkpoint"], ascending=[True, False, True]).reset_index(drop=True)
    d["p_holm"] = holm(d.p); d["s_p_holm"] = holm(d.s_p)
    d.to_csv(jr.RESULTS / "tv_main.csv", index=False)
    print(d[["rq", "outcome", "checkpoint", "delta", "lo", "hi", "p", "p_holm", "w_lo"]].round(3).to_string())


if __name__ == "__main__":
    main()
