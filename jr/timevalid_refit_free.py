"""Refit on fallback-free sprints alone (28 Dec 2026).

jr/timevalid_nofallback.py scores the main models on the test sprints that need no fallback, but those models were
trained on all earlier sprints, fallbacks included. Here both training and test sprints are restricted to sprints
where no committed issue needs a fallback (jr/fallbacks.py), and the planning-time comparisons are fitted and scored
again under the same time-valid protocol. 10,000 project resamples, unadjusted. The history features of a kept
sprint still summarise its project's earlier sprints, whatever their fallbacks.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_refit_free      (and data/raw/redhat)
Writes results/<cohort>/tv_refit_free.csv.
"""
import zlib

import numpy as np
import pandas as pd

import jr
import jr.run as run
import jr.within as jw
from jr.data import OUTCOMES
from jr.run import PLAN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.within import boot_diff, per_project, within
from phase2.data import population

run.N_BOOT = 10000
jw.N_BOOT = 10000


def main():
    fb = pd.read_csv(jr.RESULTS / "fallbacks.csv")
    free = set(fb[fb.fb_any == 0].sprint_id)
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    rows = []
    for o in ("spillover", "serious_spillover"):
        pop, y = OUTCOMES[o]
        fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        fr = fr[fr.sprint_id.isin(free)]
        n_train, n_test = int((fr.split_nonempty == "train").sum()), int((fr.split_nonempty == "test").sum())
        te, n_all, pap, tv = roll(fr, y, PLAN_SETS, "split_nonempty")
        pp = {k: per_project(te, y, v) for k, v in tv.items()}
        for a, b in (("strict+new", "strict"), ("strict+new", "scope")):
            name = f"tvrefit_{o}_{a}_{b}"
            d, lo, hi = cluster_diff(te, y, tv[a], tv[b], np.random.default_rng(zlib.crc32(name.encode())))
            wd, wlo, whi, k = boot_diff(pp[a], pp[b], name + "w")
            rows.append(dict(outcome=o, comparison=f"{a} - {b}", train_free=n_train, test_free=n_test, n=len(te),
                             projects=te.project.nunique(), positives=int(te[y].sum()), auc_a=safe_auc(te[y], tv[a]),
                             auc_b=safe_auc(te[y], tv[b]), delta=d, lo=lo, hi=hi, p=cluster_diff.last_p,
                             w_delta=wd, w_lo=wlo, w_hi=whi, w_projects=k))
            print(rows[-1], flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "tv_refit_free.csv", index=False)


if __name__ == "__main__":
    main()
