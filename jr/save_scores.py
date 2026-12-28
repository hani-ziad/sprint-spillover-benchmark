"""Scores of the early warning at 25% of the sprint, saved per test sprint (SELECTION.md, addendum 4).

Same models as in the paper: TAWOS and Red Hat with their own training sprints, the third cohort and MongoDB with the
model trained on TAWOS and Red Hat. Beside them the two board rules, and each rule as a chance from a one-variable
logistic regression fitted on the same training sprints. Writes results/scores25/<cohort>.csv.
"""
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import jr
from jr.data import OUTCOMES
from jr.run import IN_SETS, fit_predict
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load

OUT = jr.ROOT / "results" / "scores25"


def main(cohort):
    own = cohort in ("tawos_all_clean", "redhat_clean")
    f = load(cohort); f = f[f.checkpoint == .25].copy()
    te_all = f if cohort in ("mongodb_clean", "confirm2_clean") else f[f.split_nonempty == "test"]
    tr_all = f[f.split_nonempty == "train"] if own else pd.concat([load("tawos_all_clean"), load("redhat_clean")], ignore_index=True)
    tr_all = tr_all[tr_all.checkpoint == .25]; num, proj = IN_SETS["ours"]; res = []
    for o in ("serious_spillover", "spillover"):
        y = OUTCOMES[o][1]; ta = tr_all.dropna(subset=[y]).copy(); te0 = te_all.dropna(subset=[y]).copy()
        ta[y] = ta[y].astype(int); te0[y] = te0[y].astype(int); q = te0.start_date.dt.to_period("Q")
        for per in sorted(q.unique()):
            a = ta[ta.known < per.start_time]; t = te0[q == per]
            if len(a) < MIN_TRAIN or a[y].nunique() < 2:
                continue
            r = t[["sprint_id", "project"]].assign(outcome=o, y=t[y], base=a[y].mean(), model=fit_predict(GB, num, proj and own, a, t, y))
            Ra, Rt = rules(a), rules(t)
            for k in ("open count", "open share"):
                n = k.replace(" ", "_"); lr = LogisticRegression(C=1e6, max_iter=1000).fit(Ra[k].to_numpy().reshape(-1, 1), a[y])
                r[n] = Rt[k]; r[n + "_p"] = lr.predict_proba(Rt[k].to_numpy().reshape(-1, 1))[:, 1]
            res.append(r)
    d = pd.concat(res); OUT.mkdir(exist_ok=True); d.round(6).to_csv(OUT / f"{cohort}.csv", index=False)
    from sklearn.metrics import roc_auc_score as auc
    for o, g in d.groupby("outcome"):
        print(cohort, o, len(g), {c: round(auc(g.y, g[c]), 4) for c in ("model", "open_count", "open_share")}, flush=True)


if __name__ == "__main__":
    for c in sys.argv[1:]:
        main(c)
