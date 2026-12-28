"""Confirmation of the transferred early warning on unseen organisations (28 Dec 2026).

Plan, hypothesis and success rule: data_export/third/SELECTION.md, "Confirmation test". Variant A of jr/transfer_third.py,
unchanged: trained on TAWOS and Red Hat only, outcomes known before the test quarter, no project feature. Every nonempty
sprint of the test projects that is open at the checkpoint is a test sprint.

    JR_TAWOS_DIR=data/raw/mongodb JR_EXCLUDE_UNRECORDED=1 python -m jr.confirm_transfer
Writes results/<cohort>/confirm_transfer.csv and confirm_transfer_projects.csv.
"""
import numpy as np
import pandas as pd

import jr
import jr.run as run
import jr.within as jw
from jr.data import OUTCOMES
from jr.run import IN_SETS, cluster_diff, fit_predict, safe_auc
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load
from jr.within import boot_diff, per_project, within

run.N_BOOT = 10000
jw.N_BOOT = 10000


def main():
    t0 = load(jr.DATA.name); mn = pd.concat([load("tawos_all_clean"), load("redhat_clean")], ignore_index=True)
    assert not set(t0.project) & set(mn.project)
    num = IN_SETS["ours"][0]; rows, prj, ps = [], [], []
    for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover"),
                 ("spillover", OUTCOMES["spillover"][1]), ("rollover", "label_rollover")):
        for cp in (0.25, 0.5):
            te0 = t0[t0.checkpoint == cp].dropna(subset=[y]).copy(); te0[y] = te0[y].astype(int)
            a0 = mn[mn.checkpoint == cp].dropna(subset=[y]).copy(); a0[y] = a0[y].astype(int)
            q = te0.start_date.dt.to_period("Q"); S = []
            for p in sorted(q.unique()):
                a = a0[a0.known < p.start_time]
                if len(a) >= MIN_TRAIN and a[y].nunique() == 2:
                    t = te0[q == p]; S.append(pd.Series(fit_predict(GB, num, False, a, t, y), index=t.index))
            s = pd.concat(S); te = te0.loc[s.index]; pm = per_project(te, y, s); R = {k: v for k, v in rules(te).items() if k != "projected open share"}
            for k, v in R.items():
                pr = per_project(te, y, v); d, lo, hi = cluster_diff(te, y, s, v, np.random.default_rng(jr.SEED)); p = cluster_diff.last_p
                wd, wl, wh, np_ = boot_diff(pm, pr, f"conf_{o}_{cp}_{k}")
                rows.append(dict(outcome=o, checkpoint=cp, rule=k, primary=cp == 0.25 and o.startswith("serious"), n=len(te), n_all=len(te0), positives=int(te[y].sum()),
                                 model_auc=safe_auc(te[y], s), rule_auc=safe_auc(te[y], v), lead=d, lo=lo, hi=hi, p=p, within_lead=wd, w_lo=wl, w_hi=wh, projects=np_))
            for p, g in te.groupby("project"):
                prj.append(dict(outcome=o, checkpoint=cp, project=p, n=len(g), positives=int(g[y].sum()), **({k: safe_auc(g[y], v.loc[g.index]) for k, v in {"model": s, **R}.items()} if g[y].nunique() == 2 else {})))
            print(o, cp, len(te), flush=True)
    r = pd.DataFrame(rows); i = r.index[r.primary]; ps = r.p[i].sort_values(); run_ = 0
    for j, (k, v) in enumerate(ps.items()):
        run_ = max(run_, (len(ps) - j) * v); r.loc[k, "p_holm"] = min(1, run_)
    r.round(4).to_csv(jr.RESULTS / "confirm_transfer.csv", index=False); pd.DataFrame(prj).round(4).to_csv(jr.RESULTS / "confirm_transfer_projects.csv", index=False)
    pr = r[r.primary]; pos, cl = int((pr.lead > 0).sum()), int((pr.lo > 0).sum())
    print(r.round(3).to_string()); print("VERDICT", "CONFIRMED" if pos == 4 and cl >= 3 else "PARTLY" if pos == 4 and cl else "NOT CONFIRMED", pos, cl)


if __name__ == "__main__":
    main()
