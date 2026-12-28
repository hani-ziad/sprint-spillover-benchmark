"""In-sprint model against simple in-sprint rules (28 Dec 2026).

At 25% and 50% of the planned duration, on the non-empty sprints still open: gradient boosting on the full in-sprint
set ("ours": planning context plus progress counts) against rules that need no fitting, under the time-valid
protocol. Rules: the number of committed issues still open, the share of committed issues still open, and the
share still open projected to the planned end at the pace so far. Pooled and within-project AUC, and the paired
difference model minus rule with a 95% project interval (10,000 draws, unadjusted).

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_inrule      (and data/raw/redhat)
Writes results/<cohort>/tv_inrule.csv.
"""
import numpy as np
import pandas as pd

import jr
import jr.run as run
import jr.within as jw
from jr.data import OUTCOMES
from jr.run import IN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.within import boot_diff, per_project, within

run.N_BOOT = 10000
jw.N_BOOT = 10000


def rules(te):
    open_n = te["remaining_n"].fillna(0)          # committed issues not yet resolved at the checkpoint
    done_share = te["done_share"].fillna(0)
    open_share = 1 - done_share
    el = te["elapsed_frac"].clip(lower=1e-6)
    projected_open = (1 - (done_share / el).clip(upper=1)).clip(lower=0)
    return {"open count": open_n.astype(float), "open share": open_share.astype(float),
            "projected open share": projected_open.astype(float)}


def main():
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    rows = []
    for o in ("spillover", "serious_spillover"):
        y = OUTCOMES[o][1]
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, {"ours": IN_SETS["ours"]}, "split_nonempty")
            m = pd.Series(np.asarray(tv["ours"]), index=te.index)
            pm = per_project(te, y, m)
            rows.append(dict(outcome=o, checkpoint=cp, score="GB ours", n=len(te), positives=int(te[y].sum()),
                             auc=safe_auc(te[y], m), within_auc=within(pm), projects=len(pm)))
            for name, s in rules(te).items():
                d, lo, hi = cluster_diff(te, y, m, s, np.random.default_rng(jr.SEED))
                pr = per_project(te, y, s)
                wd, wlo, whi, k = boot_diff(pm, pr, f"tvinrule_{o}_{cp}_{name}")
                rows.append(dict(outcome=o, checkpoint=cp, score="rule " + name, n=len(te), positives=int(te[y].sum()),
                                 auc=safe_auc(te[y], s), within_auc=within(pr), projects=len(pr),
                                 gb_minus_rule=d, lo=lo, hi=hi, p=cluster_diff.last_p, w_gb_minus_rule=wd, w_lo=wlo, w_hi=whi))
            print(pd.DataFrame(rows[-4:]).round(3).to_string(index=False), flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "tv_inrule.csv", index=False)


if __name__ == "__main__":
    main()
