"""Time-valid rerun of the RQ3 comparisons (ours - choet), which jr/timevalid.py did not cover (17 Dec 2026).

Same rolling-origin protocol, test sprints, seeds scheme and intervals as jr/timevalid.py; only the feature
sets differ. Also scores the two parts of the gap (choet+ctx - choet, ours - choet+ctx).

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_rq3     TAWOS
    JR_TAWOS_DIR=data/raw/redhat    JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_rq3     Red Hat
Writes results/<cohort>/timevalid_rq3_auc.csv and timevalid_rq3_diff.csv.
"""
from __future__ import annotations

import pandas as pd

import jr
from jr.data import OUTCOMES
from jr.run import IN_SETS
from jr.timevalid import known, report, roll

OUT = ("spillover", "serious_spillover")
DIFFS = [("ours", "choet"), ("choet+ctx", "choet"), ("ours", "choet+ctx")]


def main():
    A, D = [], []
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"])
    c["known"] = known(c)
    sets = {k: IN_SETS[k] for k in ("choet", "choet+ctx", "ours")}
    for oname in OUT:
        y = OUTCOMES[oname][1]
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, sets, "split_nonempty")
            report("insprint", oname, cp, te, n_all, pap, tv, y, sets, DIFFS, A, D)
            print("insprint", oname, cp, len(te), n_all, flush=True)
    pd.DataFrame(A).to_csv(jr.RESULTS / "timevalid_rq3_auc.csv", index=False)
    pd.DataFrame(D).to_csv(jr.RESULTS / "timevalid_rq3_diff.csv", index=False)


if __name__ == "__main__":
    main()
