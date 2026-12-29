"""Which inputs carry the transfer to the ten organisations? (SELECTION.md, addendum 8). Writes results/transfer_ablation.csv."""
import pandas as pd

import jr
import jr.within as jw
from jr.data import OUTCOMES
from jr.run import fit_predict, safe_auc
from jr.simple_model import NUM
from jr.status_label import fast_diff
from jr.timevalid import GB, MIN_TRAIN
from jr.transfer_third import load
from jr.within import boot_diff, per_project

jw.N_BOOT = 10000
G = {"commitment": NUM[:4], "team record": NUM[4:13], "issues": NUM[13:17], "progress": NUM[17:]}
assert [len(v) for v in G.values()] == [4, 9, 4, 13]
SETS = {"full": NUM, **{"without " + k: [c for c in NUM if c not in v] for k, v in G.items()}, "progress only": G["progress"]}

mn = pd.concat([load("tawos_all_clean"), load("redhat_clean")], ignore_index=True); mn = mn[mn.checkpoint == .25]
f = load("confirm2_clean"); f = f[f.checkpoint == .25]; rows = []
for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
    a0, te0 = mn.dropna(subset=[y]).copy(), f.dropna(subset=[y]).copy(); a0[y] = a0[y].astype(int); te0[y] = te0[y].astype(int)
    q = te0.start_date.dt.to_period("Q"); S = {k: [] for k in SETS}
    for p in sorted(q.unique()):
        a, t = a0[a0.known < p.start_time], te0[q == p]
        if len(a) >= MIN_TRAIN and a[y].nunique() == 2:
            for k, n in SETS.items():
                S[k].append(pd.Series(fit_predict(GB, n, False, a, t, y), index=t.index))
    S = {k: pd.concat(v) for k, v in S.items()}; te = te0.loc[S["full"].index]; pf = per_project(te, y, S["full"])
    for k in SETS:
        r = dict(outcome=o, inputs=k, n=len(te), auc=safe_auc(te[y], S[k]))
        if k != "full":
            d = te[["project"]].assign(yy=te[y], a=S[k], b=S["full"]).reset_index(drop=True); r["change"], r["lo"], r["hi"] = fast_diff(d, "a", "b")
            r["within"], r["w_lo"], r["w_hi"], _ = boot_diff(per_project(te, y, S[k]), pf, f"abl_{o}_{k}")
        rows.append(r)
r = pd.DataFrame(rows).round(4); r.to_csv(jr.ROOT / "results" / "transfer_ablation.csv", index=False); print(r.round(3).to_string())
