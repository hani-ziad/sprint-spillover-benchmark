"""Serious rollover with the same 30-day follow-up window in training and test (SELECTION.md, addendum 11).

    JR_EXCLUDE_UNRECORDED=1 JR_TAWOS_DIR=data/raw/confirm2 python -m jr.fixed_window
Writes results/fixed_window.csv.
"""
import numpy as np
import pandas as pd
import jr, jr.within as jw
from jr.label_known import diff_p
from jr.run import IN_SETS, fit_predict, safe_auc
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load
from jr.within import boot_diff, per_project

jw.N_BOOT = 10000; DAYS = pd.Timedelta(days=30); Y = "serious_rollover_30d"


def frame(c):
    f = load(c); f = f[f.checkpoint == .25].dropna(subset=["label_serious_rollover"]).copy(); d = jr.ROOT / "data" / c
    m = pd.read_csv(d / "roll_times.csv", parse_dates=["moved"]); n = pd.read_csv(d / "rollover_frame.csv", usecols=["sprint_id", "ro_committed"]); f = f.merge(n, on="sprint_id")
    k = m.merge(f[["sprint_id", "known"]], on="sprint_id"); k = k[k.moved <= k.known + DAYS].groupby("sprint_id").size()
    f[Y] = (f.sprint_id.map(k).fillna(0) / f.ro_committed.clip(lower=1) >= .30).astype(int); f["last"] = m.moved.max(); f["same"] = f[Y] == f.label_serious_rollover
    return f


def main():
    F = {c: frame(c) for c in ("tawos_all_clean", "redhat_clean", "mongodb_clean", "confirm2_clean")}; mn = pd.concat([F["tawos_all_clean"], F["redhat_clean"]], ignore_index=True); num, proj = IN_SETS["ours"]; rows = []
    for c, f in F.items():
        own = c in ("tawos_all_clean", "redhat_clean"); te0 = f[f.split_nonempty == "test"] if own else f; n0 = len(te0); te0 = te0[te0.known + DAYS <= te0["last"]]; tr = f[f.split_nonempty == "train"] if own else mn
        q = te0.start_date.dt.to_period("Q"); S = []
        for p in sorted(q.unique()):
            a = tr[tr.known + DAYS < p.start_time]
            if len(a) >= MIN_TRAIN and a[Y].nunique() == 2: t = te0[q == p]; S.append(pd.Series(fit_predict(GB, num, proj and own, a, t, Y), index=t.index))
        s = pd.concat(S); te = te0.loc[s.index]; pm = per_project(te, Y, s)
        for r in ("open count", "open share"):
            v = rules(te)[r]; d, lo, hi, p = diff_p(te, Y, s, v); w, wl, wh, _ = boot_diff(pm, per_project(te, Y, v), f"fw_{c}_{r}")
            rows.append(dict(cohort=c, rule=r, n=len(te), dropped=n0 - len(te0), rate=te[Y].mean(), labels_changed=1 - te.same.mean(), model=safe_auc(te[Y], s), lead=d, lo=lo, hi=hi, p=p, within=w, w_lo=wl, w_hi=wh))
    r = pd.DataFrame(rows).round(4); r.to_csv(jr.ROOT / "results" / "fixed_window.csv", index=False); print(r.to_string())


if __name__ == "__main__":
    main()
