"""Refit bootstrap and calibration of the early warning at 25% of the sprint (28 Dec 2026, exploratory).

See data_export/third/SELECTION.md, addendum 2. In every draw whole projects are resampled (training and test part
together) and the in-sprint model is fitted again, so the interval includes the variance of fitting.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.refit_boot        (and data/raw/redhat)
Writes results/<cohort>/refit_boot.csv and calibration.csv.
"""
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import jr
from jr.data import OUTCOMES
from jr.run import IN_SETS, fit_predict, safe_auc
from jr.timevalid import GB, MIN_TRAIN, known
from jr.timevalid_inrule import rules
from jr.within import per_project, within

DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 200


def tv(fr, y):
    num, proj = IN_SETS["ours"]
    tr_all, te_all = fr[fr.split_nonempty == "train"], fr[fr.split_nonempty == "test"]
    q = te_all.start_date.dt.to_period("Q"); out, base = [], []
    for per in sorted(q.unique()):
        t = te_all[q == per]; a = tr_all[tr_all.known < per.start_time]
        if len(a) < MIN_TRAIN or a[y].nunique() < 2:
            continue
        out.append(pd.Series(fit_predict(GB, num, proj, a, t, y), index=t.index))
        base.append(pd.Series(a[y].mean(), index=t.index))
    s = pd.concat(out)
    return te_all.loc[s.index], s, pd.concat(base)


def deltas(te, y, s):
    R = rules(te); pm = within(per_project(te, y, s)); d = {}
    for k in ("open count", "open share"):
        d["pooled " + k] = safe_auc(te[y], s) - safe_auc(te[y], R[k])
        d["within " + k] = pm - within(per_project(te, y, R[k]))
    return d


def main():
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ro = pd.read_csv(jr.DATA / "rollover_frame.csv", usecols=["sprint_id", "label_serious_rollover"])
    c = c.merge(ro, on="sprint_id", how="left"); c = c[c.checkpoint == 0.25]
    rows, cal = [], []
    for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
        fr = c.dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, s, b = tv(fr, y); point = deltas(te, y, s); yy = te[y].to_numpy()
        lg = np.log(s.clip(1e-6, 1 - 1e-6) / (1 - s.clip(1e-6, 1 - 1e-6))).to_numpy().reshape(-1, 1)
        lr = LogisticRegression(C=1e9, max_iter=1000).fit(lg, yy)
        cal.append(dict(outcome=o, n=len(te), rate=yy.mean(), mean_pred=s.mean(), brier=((s - yy) ** 2).mean(),
                        brier_base=((b - yy) ** 2).mean(), skill=1 - ((s - yy) ** 2).mean() / ((b - yy) ** 2).mean(),
                        slope=lr.coef_[0, 0], intercept=lr.intercept_[0]))
        print(cal[-1], point, flush=True)
        pd.DataFrame(cal).round(4).to_csv(jr.RESULTS / "calibration.csv", index=False)
        by = {p: g for p, g in fr.groupby("project")}; P = np.array(sorted(by)); rng = np.random.default_rng(jr.SEED); D = []
        for i in range(DRAWS):
            # a project drawn twice counts as two projects within, and as one category for the project feature
            f2 = pd.concat([by[p] for p in rng.choice(P, len(P))], ignore_index=True)
            try:
                t2, s2, _ = tv(f2, y); D.append(deltas(t2, y, s2))
            except ValueError:
                continue
            if i % 20 == 19:
                print(o, i + 1, flush=True)
        D = pd.DataFrame(D)
        for k, v in point.items():
            rows.append(dict(outcome=o, comparison=k, delta=v, lo=D[k].quantile(.025), hi=D[k].quantile(.975), median=D[k].median(), draws=len(D)))
        pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "refit_boot.csv", index=False)
    print(pd.DataFrame(rows).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
