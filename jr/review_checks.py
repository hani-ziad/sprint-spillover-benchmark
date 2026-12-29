"""Checks asked for by an outside review (SELECTION.md, addendum 10). Ten organisations, 25% of the sprint, models trained on TAWOS and Red Hat.

    JR_EXCLUDE_UNRECORDED=1 JR_TAWOS_DIR=data/raw/confirm2 python -m jr.review_checks
Writes results/review_two_number.csv and results/review_orgs.csv. Rollover training labels as known at the cutoff (addendum 9).
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
import jr
from jr.data import OUTCOMES
from jr.label_known import asknown, withtimes
from jr.run import fit_predict, safe_auc
from jr.simple_model import NUM, lr2
from jr.status_label import fast_diff
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load

B = 10000


def main():
    mn = pd.concat([withtimes(c) for c in ("tawos_all_clean", "redhat_clean")], ignore_index=True); mn = mn[mn.checkpoint == .25]; f = load("confirm2_clean"); f = f[f.checkpoint == .25]; A, O = [], []
    for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
        a0, te0 = mn.dropna(subset=[y]).copy(), f.dropna(subset=[y]).copy(); a0[y] = a0[y].astype(int); te0[y] = te0[y].astype(int); q = te0.start_date.dt.to_period("Q"); S = []
        for p in sorted(q.unique()):
            a, t = a0[a0.known < p.start_time], te0[q == p]
            if len(a) < MIN_TRAIN: continue
            if "rollover" in y: a = asknown(a, y, p.start_time)
            S.append(t[["project"]].assign(yy=t[y], base=a[y].mean(), model=fit_predict(GB, NUM, False, a, t, y), two=lr2(a, t, y)))
        d = pd.concat(S); R = rules(te0.loc[d.index]); d["open_count"], d["open_share"] = R["open count"], R["open share"]; d["org"] = d.project.str.split().str[0]; d = d.reset_index(drop=True)
        P = d.project.unique(); G = np.array([(d.project == p).to_numpy() for p in P]); W = np.stack([np.bincount(r, minlength=len(P)) for r in np.random.default_rng(jr.SEED).integers(0, len(P), (B, len(P)))]); n = W @ G.sum(1); yy = d.yy.to_numpy()
        def cmp(name, u, v):
            q_ = np.quantile((W @ (G @ (u - v))) / n, (.025, .975)); A.append(dict(outcome=o, what=name, full=u.mean(), two=v.mean(), diff=(u - v).mean(), lo=q_[0], hi=q_[1]))
        for t in (.5, .6, .7, .8, .9):
            g = lambda s: 100. * (s >= t) * np.where(yy == 1, 1., -t / (1 - t)); cmp(f"net benefit {t}", g(d.model.to_numpy()), g(d.two.to_numpy()))
        cmp("Brier", (d.model.to_numpy() - yy) ** 2, (d.two.to_numpy() - yy) ** 2)
        for k in ("model", "two"):
            z = np.log(d[k].clip(1e-6, 1 - 1e-6) / (1 - d[k].clip(1e-6, 1 - 1e-6))).to_numpy().reshape(-1, 1); m = LogisticRegression(C=1e6, max_iter=1000).fit(z, yy); A.append(dict(outcome=o, what=f"calibration slope {k}", full=m.coef_[0, 0], two=d[k].mean() - yy.mean()))
        tie = np.random.default_rng(jr.SEED).random(len(d)); m = int(.2 * len(d))
        for k in ("model", "two", "open_share", "open_count"): A.append(dict(outcome=o, what=f"safest fifth {k}", full=1 - yy[np.lexsort((tie, d[k]))[:m]].mean(), two=1 - yy.mean()))
        for r in ("open_count", "open_share", "two"):
            l, lo, hi = fast_diff(d.assign(project=d.org), "model", r); L = [fast_diff(d[d.org != g].reset_index(drop=True), "model", r) for g in d.org.unique()]
            e = np.array([safe_auc(g.yy, g.model) - safe_auc(g.yy, g[r]) for _, g in d.groupby("project") if min(g.yy.sum(), (1 - g.yy).sum()) >= 5]); I = np.random.default_rng(jr.SEED).integers(0, len(e), (B, len(e))); eq = np.quantile(e[I].mean(1), (.025, .975))
            O.append(dict(outcome=o, over=r, lead=l, org_lo=lo, org_hi=hi, leave_one_out_min=min(x[0] for x in L), leave_one_out_max=max(x[0] for x in L), leave_one_out_min_lo=min(x[1] for x in L), projects=len(e), equal_weight=e.mean(), eq_lo=eq[0], eq_hi=eq[1], median=np.median(e), positive=(e > 0).sum()))
    for n_, r in (("review_two_number", A), ("review_orgs", O)):
        r = pd.DataFrame(r).round(4); r.to_csv(jr.ROOT / "results" / f"{n_}.csv", index=False); print(r.to_string())


if __name__ == "__main__":
    main()
