"""Is a two-number model enough on unseen organisations? (SELECTION.md, addendum 7). Trained on TAWOS and Red Hat only, 25% of the sprint.

    OMP_NUM_THREADS=1 JR_EXCLUDE_UNRECORDED=1 JR_TAWOS_DIR=data/raw/confirm2 python -m jr.two_number_transfer
Writes results/two_number_transfer.csv.
"""
import numpy as np
import pandas as pd

import jr
import jr.within as jw
from jr.data import OUTCOMES
from jr.run import fit_predict, safe_auc
from jr.simple_model import NUM, lr2, lrf
from jr.status_label import fast_diff
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load
from jr.within import boot_diff, per_project, within

jw.N_BOOT = 10000


def main():
    mn = pd.concat([load("tawos_all_clean"), load("redhat_clean")], ignore_index=True); mn = mn[mn.checkpoint == .25]; rows = []
    for c in ("confirm2_clean", "mongodb_clean"):
        f = load(c); f = f[f.checkpoint == .25]
        for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
            a0, te0 = mn.dropna(subset=[y]).copy(), f.dropna(subset=[y]).copy(); a0[y] = a0[y].astype(int); te0[y] = te0[y].astype(int)
            q = te0.start_date.dt.to_period("Q"); S = {k: [] for k in ("GB", "LR-2", "LR-full")}
            for p in sorted(q.unique()):
                a, t = a0[a0.known < p.start_time], te0[q == p]
                if len(a) >= MIN_TRAIN and a[y].nunique() == 2:
                    for k, v in (("GB", fit_predict(GB, NUM, False, a, t, y)), ("LR-2", lr2(a, t, y)), ("LR-full", lrf(a, t, y, False))):
                        S[k].append(pd.Series(v, index=t.index))
            S = {k: pd.concat(v) for k, v in S.items()}; te = te0.loc[S["GB"].index]; R = {k: v for k, v in rules(te).items() if k in ("open count", "open share")}
            T = {**S, **R}; d = te[["project"]].assign(yy=te[y], **{k.replace(" ", "_"): v for k, v in T.items()}).reset_index(drop=True); P = {k: per_project(te, y, v) for k, v in T.items()}
            for x, z in (("GB", "LR-2"), ("GB", "LR-full"), ("LR-2", "open count"), ("LR-2", "open share")):
                l, lo, hi = fast_diff(d, x.replace(" ", "_"), z.replace(" ", "_")); w, wl, wh, _ = boot_diff(P[x], P[z], f"two_{c}_{o}_{x}_{z}")
                rows.append(dict(cohort=c, outcome=o, n=len(te), a=x, b=z, auc_a=safe_auc(te[y], T[x]), auc_b=safe_auc(te[y], T[z]), lead=l, lo=lo, hi=hi, within=w, w_lo=wl, w_hi=wh))
    r = pd.DataFrame(rows).round(4); r.to_csv(jr.ROOT / "results" / "two_number_transfer.csv", index=False); print(r.round(3).to_string())


if __name__ == "__main__":
    main()
