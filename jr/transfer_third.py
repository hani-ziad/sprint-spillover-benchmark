"""Early warning in the third cohort with a model trained on the two main cohorts (28 Dec 2026, exploratory).

See data_export/third/SELECTION.md, addendum 2. Variant A trains on TAWOS and Red Hat only; variant B adds the third
cohort's own training sprints. No project feature. For every calendar quarter only sprints whose outcome was known
before the quarter are used. Scored on the same test sprints as the third cohort's own model.

    JR_TAWOS_DIR=data/raw/other JR_EXCLUDE_UNRECORDED=1 python -m jr.transfer_third
Writes results/other_clean/transfer_third.csv and transfer_third_projects.csv.
"""
import numpy as np
import pandas as pd

import jr
import jr.run as run
import jr.within as jw
from jr.data import OUTCOMES
from jr.run import IN_SETS, cluster_diff, fit_predict, safe_auc
from jr.timevalid import GB, known, roll
from jr.timevalid_inrule import rules
from jr.within import boot_diff, per_project, within

run.N_BOOT = 10000
jw.N_BOOT = 10000


def load(cohort):
    d = jr.ROOT / "data" / cohort
    c = pd.read_csv(d / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ro = pd.read_csv(d / "rollover_frame.csv", usecols=["sprint_id", "label_rollover", "label_serious_rollover"])
    return c.merge(ro, on="sprint_id", how="left").assign(cohort=cohort)


def main():
    third, main_ = load("other_clean"), pd.concat([load("tawos_all_clean"), load("redhat_clean")], ignore_index=True)
    num = IN_SETS["ours"][0]
    rows, prj = [], []
    for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover"),
                 ("spillover", OUTCOMES["spillover"][1]), ("rollover", "label_rollover")):
        for cp in (0.25, 0.5):
            fr = third[third.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            mn = main_[main_.checkpoint == cp].dropna(subset=[y]).copy(); mn[y] = mn[y].astype(int)
            te, _, _, own = roll(fr, y, {"ours": IN_SETS["ours"]}, "split_nonempty")
            q = te.start_date.dt.to_period("Q"); A, B, ntr = [], [], []
            for per in sorted(q.unique()):
                t = te[q == per]
                a = mn[mn.known < per.start_time]
                b = pd.concat([a, fr[(fr.split_nonempty == "train") & (fr.known < per.start_time)]])
                A.append(pd.Series(fit_predict(GB, num, False, a, t, y), index=t.index))
                B.append(pd.Series(fit_predict(GB, num, False, b, t, y), index=t.index)); ntr.append(len(a))
            S = {"A main cohorts only": pd.concat(A).loc[te.index], "B main and own": pd.concat(B).loc[te.index],
                 "own": pd.Series(np.asarray(own["ours"]), index=te.index)}
            R = {k: v for k, v in rules(te).items() if k != "projected open share"}
            for m, s in S.items():
                pm = per_project(te, y, s)
                r = dict(outcome=o, checkpoint=cp, model=m, n=len(te), positives=int(te[y].sum()), train_min=min(ntr),
                         train_max=max(ntr), auc=safe_auc(te[y], s), within_auc=within(pm))
                for name, v in R.items():
                    k = name.replace("open ", "")
                    r[k + "_auc"] = safe_auc(te[y], v); pr = per_project(te, y, v); r[k + "_within"] = within(pr)
                    r["d_" + k], r["lo_" + k], r["hi_" + k] = cluster_diff(te, y, s, v, np.random.default_rng(jr.SEED))
                    r["wd_" + k], r["wlo_" + k], r["whi_" + k], _ = boot_diff(pm, pr, f"tr3_{o}_{cp}_{m}_{name}")
                rows.append(r)
            for p, g in te.groupby("project"):
                if g[y].nunique() == 2:
                    prj.append(dict(outcome=o, checkpoint=cp, project=p, n=len(g), positives=int(g[y].sum()),
                                    **{k: safe_auc(g[y], v.loc[g.index]) for k, v in {**S, **R}.items()}))
            print(pd.DataFrame(rows[-3:]).round(3).T.to_string(), flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "transfer_third.csv", index=False)
    pd.DataFrame(prj).round(4).to_csv(jr.RESULTS / "transfer_third_projects.csv", index=False)


if __name__ == "__main__":
    main()
