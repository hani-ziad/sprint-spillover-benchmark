"""Small trained baselines for the early warning (28 Dec 2026, exploratory; SELECTION.md, addendum 3).

LR-2: logistic regression on the open count (log1p) and the open share. LR-full: logistic regression on the whole
in-sprint feature set (median imputation, scaling, project one-hot where the main model has it). Same time-valid
protocol as jr/timevalid.py; for the third cohort also trained on TAWOS and Red Hat only (no project feature).

    JR_TAWOS_DIR=data/raw/... JR_EXCLUDE_UNRECORDED=1 python -m jr.simple_model
Writes results/<cohort>/simple_model.csv.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import jr
import jr.run as run
import jr.within as jw
from jr.data import OUTCOMES
from jr.known_labels import at_cutoff
from jr.run import IN_SETS, cluster_diff, fit_predict, safe_auc
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load
from jr.within import boot_diff, per_project, within

run.N_BOOT = 10000
jw.N_BOOT = 10000
NUM = IN_SETS["ours"][0]


def two(f):
    r = rules(f); return pd.DataFrame({"n": np.log1p(r["open count"]), "s": r["open share"]}, index=f.index)


def lr2(a, t, y):
    a = at_cutoff(a, t, y)
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(two(a), a[y]); return m.predict_proba(two(t))[:, 1]


def lrf(a, t, y, proj):
    a = at_cutoff(a, t, y)
    parts = [("n", make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler()), NUM)]
    if proj:
        parts.append(("p", OneHotEncoder(handle_unknown="ignore"), ["project"]))
    m = make_pipeline(ColumnTransformer(parts), LogisticRegression(max_iter=5000)).fit(a, a[y]); return m.predict_proba(t)[:, 1]


def main():
    co = jr.DATA.name; f0 = load(co); arms = [("own", None)]
    if co == "other_clean":
        arms.append(("transferred", pd.concat([load("tawos_all_clean"), load("redhat_clean")], ignore_index=True)))
    rows = []
    for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
        for cp in (0.25, 0.5):
            fr = f0[f0.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            tr0, te0 = fr[fr.split_nonempty == "train"], fr[fr.split_nonempty == "test"]; q = te0.start_date.dt.to_period("Q")
            # the scored test sprints are those of the main protocol in every arm
            ok = [p for p in sorted(q.unique()) if len(a := tr0[tr0.known < p.start_time]) >= MIN_TRAIN and a[y].nunique() == 2]
            te = te0[q.isin(ok)]
            for arm, mn in arms:
                S = {k: [] for k in ("GB", "LR-2", "LR-full")}
                pool = tr0 if mn is None else mn[mn.checkpoint == cp].dropna(subset=[y]).assign(**{y: lambda d: d[y].astype(int)})
                for p in ok:
                    a, t = pool[pool.known < p.start_time], te0[q == p]
                    S["GB"].append(pd.Series(fit_predict(GB, NUM, mn is None, a, t, y), index=t.index))
                    S["LR-2"].append(pd.Series(lr2(a, t, y), index=t.index)); S["LR-full"].append(pd.Series(lrf(a, t, y, mn is None), index=t.index))
                S = {k: pd.concat(v).loc[te.index] for k, v in S.items()}
                R = rules(te); pg = per_project(te, y, S["GB"])
                for k in ("LR-2", "LR-full"):
                    pk = per_project(te, y, S[k]); r = dict(arm=arm, outcome=o, checkpoint=cp, model=k, n=len(te), auc=safe_auc(te[y], S[k]), within_auc=within(pk), gb_auc=safe_auc(te[y], S["GB"]))
                    r["gb_minus"], r["lo"], r["hi"] = cluster_diff(te, y, S["GB"], S[k], np.random.default_rng(jr.SEED))
                    r["w_gb_minus"], r["w_lo"], r["w_hi"], _ = boot_diff(pg, pk, f"sm_{arm}_{o}_{cp}_{k}")
                    for nm in ("open count", "open share"):
                        z = nm.split()[1]; r["over_" + z], r["lo_" + z], r["hi_" + z] = cluster_diff(te, y, S[k], R[nm], np.random.default_rng(jr.SEED))
                    rows.append(r)
                print(pd.DataFrame(rows[-2:]).round(3).T.to_string(), flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "simple_model.csv", index=False)


if __name__ == "__main__":
    main()
