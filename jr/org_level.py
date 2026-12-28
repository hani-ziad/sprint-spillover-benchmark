"""The early lead by organisation (SELECTION.md, addendum 5). Writes results/org_level.csv."""
import pandas as pd
import jr
from jr.run import safe_auc
from jr.status_label import fast_diff
from jr.timevalid import org

rows = []
for c in ("tawos_all_clean", "redhat_clean", "other_clean", "mongodb_clean"):
    d = pd.read_csv(jr.ROOT / "results" / "scores25" / f"{c}.csv"); d = d[d.outcome == "serious_spillover"].copy()
    d["org"] = "MongoDB" if c == "mongodb_clean" else "Red Hat" if c == "redhat_clean" else d.project.map(org); d["yy"] = d.y
    if c == "tawos_all_clean":
        print(sorted(d.org.unique()), d.org.nunique())
        for k in ("open_count", "open_share"):
            print("TAWOS, organisations resampled", k, [round(x, 4) for x in fast_diff(d.assign(project=d.org).reset_index(drop=True), "model", k)])
    for o, g in d.groupby("org"):
        n1, n0 = int(g.y.sum()), int((1 - g.y).sum())
        r = dict(org=o, cohort=c, projects=g.project.nunique(), n=len(g), not_serious=n0)
        if min(n1, n0) >= 5:
            r.update({f"d_{k}": safe_auc(g.y, g.model) - safe_auc(g.y, g[k]) for k in ("open_count", "open_share")})
        rows.append(r)
r = pd.DataFrame(rows).round(3); r.to_csv(jr.ROOT / "results" / "org_level.csv", index=False); print(r.to_string())
