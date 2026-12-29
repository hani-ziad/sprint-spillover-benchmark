"""Rollover labels as they stood at each training cutoff (29 Dec 2026, after an outside review).

The stricter label counts an unresolved issue that was later put into another sprint, whenever that happened. A training
sprint was treated as known once it had closed, so an issue moved after the training cutoff was already counted. Here the
label of a training sprint is computed from the moves recorded before the cutoff of the quarter. Test labels are unchanged.
Needs data/<cohort>/roll_times.csv (jr.roll_times).

    JR_EXCLUDE_UNRECORDED=1 python -m jr.label_known
Writes results/label_known.csv: the published lead and the lead with labels known at the cutoff.
"""
import sys
import numpy as np
import pandas as pd
import jr, jr.run as run, jr.within as jw
from jr.run import IN_SETS, fit_predict, safe_auc
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load
from jr.within import boot_diff, per_project

run.N_BOOT = jw.N_BOOT = 10000
D = jr.ROOT / "data"; CUT = {"label_rollover": 1e-12, "label_serious_rollover": .30}


def withtimes(c):
    f = load(c); t = pd.read_csv(D / c / "roll_times.csv", parse_dates=["moved"]).groupby("sprint_id").moved.apply(lambda s: np.sort(s.values.astype("datetime64[ns]")))
    n = pd.read_csv(D / c / "rollover_frame.csv", usecols=["sprint_id", "ro_committed"]); f = f.merge(n, on="sprint_id", how="left"); f["moves"] = f.sprint_id.map(t)
    return f


def asknown(a, y, cut):
    k = np.array([0 if not isinstance(m, np.ndarray) else np.searchsorted(m, np.datetime64(cut)) for m in a.moves]); return a.assign(**{y: (k / a.ro_committed.clip(lower=1) >= CUT[y]).astype(int)})


def diff_p(te, y, a, b, B=10000):
    """Pooled AUC difference, 95% project interval and p-value, as jr.run.cluster_diff, from pair counts of project pairs."""
    P = te.project.unique(); ix = {p: i for i, p in enumerate(P)}; g = te.project.map(ix).to_numpy(); yy = te[y].to_numpy(); K = len(P); M = []
    for s in (np.asarray(a, float), np.asarray(b, float)):
        w = np.zeros((K, K)); neg = [np.sort(s[(g == j) & (yy == 0)]) for j in range(K)]
        for i in range(K):
            v = s[(g == i) & (yy == 1)]
            for j in range(K): w[i, j] = (np.searchsorted(neg[j], v, "left") + np.searchsorted(neg[j], v, "right")).sum() / 2
        M.append(w)
    n1 = np.array([((g == i) & (yy == 1)).sum() for i in range(K)]); n0 = np.array([((g == i) & (yy == 0)).sum() for i in range(K)]); D_ = M[0] - M[1]
    W = np.stack([np.bincount(r, minlength=K) for r in np.random.default_rng(jr.SEED).integers(0, K, (B, K))]); den = (W @ n1) * (W @ n0); ok = den > 0
    x = np.einsum("bi,ij,bj->b", W, D_, W)[ok] / den[ok]; lo, hi = np.quantile(x, (.025, .975))
    return D_.sum() / (n1.sum() * n0.sum()), lo, hi, min(1, 2 * min((x <= 0).mean(), (x >= 0).mean()) + 1 / len(x))


def main():
    F = {c: withtimes(c) for c in ("tawos_all_clean", "redhat_clean", "other_clean")}; mn = pd.concat([F["tawos_all_clean"], F["redhat_clean"]], ignore_index=True); rows = []
    jobs = [(c, "own", F[c][F[c].split_nonempty == "test"], F[c][F[c].split_nonempty == "train"]) for c in F] + [("other_clean", "transferred", F["other_clean"][F["other_clean"].split_nonempty == "test"], mn)]
    jobs += [(c, "transferred", load(c), mn) for c in ("mongodb_clean", "confirm2_clean")]
    num, proj = IN_SETS["ours"]
    part = sys.argv[1:]  # optional: one job number per process, joined afterwards
    for c, arm, te_, tr_ in ([jobs[int(part[0])]] if part else jobs):
        for y in CUT:
            for cp in (.25, .5):
                te0 = te_[te_.checkpoint == cp].dropna(subset=[y]).copy(); te0[y] = te0[y].astype(int); a0 = tr_[tr_.checkpoint == cp].dropna(subset=[y]).copy(); a0[y] = a0[y].astype(int)
                if c == "other_clean" and arm == "transferred":  # the same test sprints as the cohort's own model
                    o_ = F[c][(F[c].split_nonempty == "train") & (F[c].checkpoint == cp)].dropna(subset=[y]); te0 = te0[[(o_.known < s.to_period("Q").start_time).sum() >= MIN_TRAIN for s in te0.start_date]]
                q = te0.start_date.dt.to_period("Q"); P, N, ch, tot = [], [], 0, 0
                for p in sorted(q.unique()):
                    a = a0[a0.known < p.start_time]; b = asknown(a, y, p.start_time) if len(a) else a
                    if len(a) < MIN_TRAIN or a[y].nunique() < 2: continue
                    t = te0[q == p]; ch += int((a[y] != b[y]).sum()); tot += len(a)
                    P.append(pd.Series(fit_predict(GB, num, proj and arm == "own", a, t, y), index=t.index)); N.append(pd.Series(fit_predict(GB, num, proj and arm == "own", b, t, y), index=t.index))
                P, N = pd.concat(P), pd.concat(N); te = te0.loc[P.index]; pn = per_project(te, y, N)
                for r, v in rules(te).items():
                    if r.startswith("proj"): continue
                    d0 = safe_auc(te[y], P) - safe_auc(te[y], v); d, lo, hi, pv = diff_p(te, y, N, v); wd, wl, wh, _ = boot_diff(pn, per_project(te, y, v), f"lk_{c}_{arm}_{y}_{cp}_{r}")
                    rows.append(dict(cohort=c, arm=arm, outcome=y[6:], checkpoint=cp, rule=r, n=len(te), labels_changed=ch / tot, published=d0, lead=d, lo=lo, hi=hi, p=pv, within=wd, w_lo=wl, w_hi=wh))
                print(c, arm, y, cp, flush=True)
    r = pd.DataFrame(rows).round(4); r.to_csv(jr.ROOT / "results" / ("label_known.csv" if not part else f"label_known_part{part[0]}.csv"), index=False); print(r.to_string())


if __name__ == "__main__":
    main()
