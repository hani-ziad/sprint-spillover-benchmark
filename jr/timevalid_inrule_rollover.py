"""In-sprint model against in-sprint rules on the stricter rollover labels (28 Dec 2026).

Same as jr/timevalid_inrule.py, but the outcome is the rollover label of jr/rollover.py: a committed issue counts
only if it is unresolved at the planned end and the team later put it into another sprint. Features are unchanged.
10,000 project resamples, unadjusted.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_inrule_rollover   (and data/raw/redhat)
Writes results/<cohort>/tv_inrule_rollover.csv.
"""
import numpy as np
import pandas as pd

import jr
import jr.run as run
import jr.within as jw
from jr.run import IN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.timevalid_inrule import rules
from jr.within import boot_diff, per_project, within

run.N_BOOT = 10000
jw.N_BOOT = 10000


def main():
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ro = pd.read_csv(jr.DATA / "rollover_frame.csv", usecols=["sprint_id", "label_rollover", "label_serious_rollover"])
    c = c.merge(ro, on="sprint_id", how="left")
    rows = []
    for o, y in (("rollover", "label_rollover"), ("serious_rollover", "label_serious_rollover")):
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, {"ours": IN_SETS["ours"], "plan": run.PLAN_SETS["strict+new"]}, "split_nonempty")
            m = pd.Series(np.asarray(tv["ours"]), index=te.index)
            pm = per_project(te, y, m)
            pl = pd.Series(np.asarray(tv["plan"]), index=te.index)
            rows.append(dict(outcome=o, checkpoint=cp, score="GB ours", n=len(te), positives=int(te[y].sum()),
                             auc=safe_auc(te[y], m), within_auc=within(pm), projects=len(pm)))
            cand = dict(rules(te)); cand["GB planning only"] = pl
            for name, s in cand.items():
                d, lo, hi = cluster_diff(te, y, m, s, np.random.default_rng(jr.SEED))
                pr = per_project(te, y, s)
                wd, wlo, whi, k = boot_diff(pm, pr, f"tvinrulero_{o}_{cp}_{name}")
                rows.append(dict(outcome=o, checkpoint=cp, score=("rule " if name != "GB planning only" else "") + name,
                                 n=len(te), positives=int(te[y].sum()), auc=safe_auc(te[y], s), within_auc=within(pr),
                                 projects=len(pr), gb_minus_rule=d, lo=lo, hi=hi, p=cluster_diff.last_p,
                                 w_gb_minus_rule=wd, w_lo=wlo, w_hi=whi))
            print(pd.DataFrame(rows[-5:]).round(3).to_string(index=False), flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "tv_inrule_rollover.csv", index=False)


if __name__ == "__main__":
    main()
