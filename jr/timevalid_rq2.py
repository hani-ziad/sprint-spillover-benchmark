"""Matched ablation for RQ2 (17 Dec 2026): the same planning context in both arms.

ours = planning context (strict+new) + progress counts; worki = burndown shape alone. That contrast mixes
context with progress. Here: ctx = strict+new; ctx+worki = context + burndown shape; ours = context + progress.
Same rolling-origin protocol, test sprints and intervals as jr/timevalid.py.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_rq2     TAWOS
    JR_TAWOS_DIR=data/raw/redhat    JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_rq2     Red Hat
Writes results/<cohort>/timevalid_rq2_auc.csv and timevalid_rq2_diff.csv.
"""
from __future__ import annotations

import pandas as pd

import jr
from jr.data import OUTCOMES
from jr.run import IN_SETS, PLAN_SETS
from jr.timevalid import known, report, roll

OUT = ("spillover", "serious_spillover")
DIFFS = [("ours", "ctx+worki"), ("ctx+worki", "ctx"), ("ours", "ctx"), ("ours+worki", "ours")]


def main():
    A, D = [], []
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"])
    c["known"] = known(c)
    ctx_num, ctx_proj = PLAN_SETS["strict+new"]
    wk_num = [x for x in IN_SETS["worki"][0] if x not in ctx_num]
    sets = {"ctx": (list(ctx_num), ctx_proj), "ctx+worki": (list(ctx_num) + wk_num, ctx_proj),
            "ours": IN_SETS["ours"], "ours+worki": IN_SETS["ours+worki"]}
    assert IN_SETS["ours"][1] == ctx_proj and set(ctx_num) <= set(IN_SETS["ours"][0])
    for oname in OUT:
        y = OUTCOMES[oname][1]
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, sets, "split_nonempty")
            report("insprint", oname, cp, te, n_all, pap, tv, y, sets, DIFFS, A, D)
            print("insprint", oname, cp, len(te), n_all, flush=True)
    pd.DataFrame(A).to_csv(jr.RESULTS / "timevalid_rq2_auc.csv", index=False)
    pd.DataFrame(D).to_csv(jr.RESULTS / "timevalid_rq2_diff.csv", index=False)


if __name__ == "__main__":
    main()
