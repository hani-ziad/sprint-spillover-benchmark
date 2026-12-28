"""The early lead when "serious" means 20% or 50% left over instead of 30% (SELECTION.md, addendum 6). Writes results/other_lines.csv."""
import pandas as pd
import jr
from jr.run import IN_SETS, fit_predict, safe_auc
from jr.status_label import fast_diff
from jr.timevalid import GB, MIN_TRAIN
from jr.timevalid_inrule import rules
from jr.transfer_third import load
from jr.within import per_project, within

rows = []
for c in ("tawos_all_clean", "redhat_clean", "confirm2_clean"):
    own = c != "confirm2_clean"; f = load(c); f = f[f.checkpoint == .25].copy()
    te_all = f[f.split_nonempty == "test"] if own else f
    tr_all = f[f.split_nonempty == "train"] if own else pd.concat([load("tawos_all_clean"), load("redhat_clean")], ignore_index=True)
    tr_all = tr_all[tr_all.checkpoint == .25]; num, proj = IN_SETS["ours"]
    for y in ("label_serious_spillover_20", "label_serious_spillover", "label_serious_spillover_50"):
        ta = tr_all.dropna(subset=[y]).copy(); te = te_all.dropna(subset=[y]).copy(); ta[y] = ta[y].astype(int); te[y] = te[y].astype(int)
        q = te.start_date.dt.to_period("Q"); S = []
        for per in sorted(q.unique()):
            a = ta[ta.known < per.start_time]; t = te[q == per]
            if len(a) >= MIN_TRAIN and a[y].nunique() == 2:
                S.append(pd.Series(fit_predict(GB, num, proj and own, a, t, y), index=t.index))
        s = pd.concat(S); te = te.loc[s.index].assign(model=s, yy=lambda d: d[y]); R = rules(te)
        for k in ("open count", "open share"):
            te["rule"] = R[k]; d, lo, hi = fast_diff(te.reset_index(drop=True), "model", "rule")
            w = within(per_project(te, y, te.model)) - within(per_project(te, y, te.rule))
            rows.append(dict(cohort=c, label=y, rate=te[y].mean(), n=len(te), rule=k, model=safe_auc(te[y], te.model), lead=d, lo=lo, hi=hi, within=w))
r = pd.DataFrame(rows).round(3); r.to_csv(jr.ROOT / "results" / "other_lines.csv", index=False); print(r.to_string())
