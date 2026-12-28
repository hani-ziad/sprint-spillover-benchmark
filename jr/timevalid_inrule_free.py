"""In-sprint model against board rules, refitted on fallback-free sprints alone (28 Dec 2026).

jr/timevalid_inrule.py and jr/timevalid_inrule_rollover.py train on all earlier sprints, fallbacks included. Here both
training and test sprints are restricted to sprints where no committed issue needs a fallback (jr/fallbacks.py), and the
serious labels (unresolved and rolled over) are fitted and scored again at both checkpoints under the same time-valid
protocol. 10,000 project resamples, unadjusted.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_inrule_free   (and data/raw/redhat)
Writes results/<cohort>/tv_inrule_free.csv.
"""
import numpy as np
import pandas as pd

import jr
import jr.run as run
import jr.within as jw
from jr.data import OUTCOMES
from jr.run import IN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.timevalid_inrule import rules
from jr.within import boot_diff, per_project, within

run.N_BOOT = 10000
jw.N_BOOT = 10000


def main():
    fb = pd.read_csv(jr.RESULTS / "fallbacks.csv")
    free = set(fb[fb.fb_any == 0].sprint_id)
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ro = pd.read_csv(jr.DATA / "rollover_frame.csv", usecols=["sprint_id", "label_serious_rollover"])
    c = c.merge(ro, on="sprint_id", how="left")
    c = c[c.sprint_id.isin(free)]
    rows = []
    for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            n_train, n_test = int((fr.split_nonempty == "train").sum()), int((fr.split_nonempty == "test").sum())
            te, n_all, pap, tv = roll(fr, y, {"ours": IN_SETS["ours"]}, "split_nonempty")
            m = pd.Series(np.asarray(tv["ours"]), index=te.index)
            pm = per_project(te, y, m)
            rows.append(dict(outcome=o, checkpoint=cp, score="GB ours", train_free=n_train, test_free=n_test, n=len(te),
                             positives=int(te[y].sum()), auc=safe_auc(te[y], m), within_auc=within(pm), projects=len(pm)))
            for name, s in rules(te).items():
                d, lo, hi = cluster_diff(te, y, m, s, np.random.default_rng(jr.SEED))
                pr = per_project(te, y, s)
                wd, wlo, whi, k = boot_diff(pm, pr, f"tvinrulefree_{o}_{cp}_{name}")
                rows.append(dict(outcome=o, checkpoint=cp, score="rule " + name, train_free=n_train, test_free=n_test,
                                 n=len(te), positives=int(te[y].sum()), auc=safe_auc(te[y], s), within_auc=within(pr),
                                 projects=len(pr), gb_minus_rule=d, lo=lo, hi=hi, p=cluster_diff.last_p,
                                 w_gb_minus_rule=wd, w_lo=wlo, w_hi=whi))
            print(pd.DataFrame(rows[-4:]).round(3).to_string(index=False), flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "tv_inrule_free.csv", index=False)


if __name__ == "__main__":
    main()
