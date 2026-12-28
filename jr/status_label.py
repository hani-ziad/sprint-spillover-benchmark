"""Check of the "left over" labels against each issue's workflow status at the planned end (SELECTION.md, addendum 4 A).

Automatic, on tracker data; not the hand check by two raters. Needs data/raw/status/*_status.json (data_export/pull_status_log.js),
pairs_<cohort>.csv (jr/status_ids.py) and results/scores25 (jr/save_scores.py). The predictions are not refitted.
Writes results/status_label.csv (issues) and results/status_label_auc.csv (scores against the new labels).
"""
import json
import re
from bisect import bisect_right

import numpy as np
import pandas as pd

import jr
from jr.run import safe_auc

N_BOOT = 10000
RAW = jr.ROOT / "data" / "raw" / "status"
HANDED = re.compile("review|verif|qa|qe|test|modified|release|merge|accept|approv|staged|deliver|fixed", re.I)
SITES = {"redhat_clean": [("redhat", 0)], "other_clean": [("onap", 0), ("sonar", 1), ("percona", 2)], "mongodb_clean": [("mongodb", 0)]}


def status_at(cohort):
    pairs = pd.read_csv(RAW / f"pairs_{cohort}.csv", parse_dates=["start_date", "end_date"]); H, NOW, CAT = {}, {}, {}
    for s, k in SITES[cohort]:
        d = json.loads((RAW / f"{s}_status.json").read_text()); assert not d["errors"], d["errors"][:3]
        print(s, "asked", d["asked"], "returned", len(d["now"]))
        for i, n, c in d["now"]:
            NOW[int(i) + k * 10**8] = n; CAT[(k, n)] = c
        CAT.update({(k, n): c for n, c in d["cats"].items() if (k, n) not in CAT})
        for i, a, b, t in d["log"]:
            H.setdefault(int(i) + k * 10**8, []).append((pd.Timestamp(t).tz_convert("UTC").tz_localize(None), a, b))
    agree = []
    for h in H.values():
        h.sort(key=lambda e: e[0])
    out = []
    for i, end in zip(pairs.issue_id, pairs.end_date):
        if i not in NOW:
            out.append((None, "missing")); continue
        h = H.get(i, []); j = bisect_right([e[0] for e in h], end)
        s = h[j - 1][2] if j else (h[0][1] if h else NOW[i]); c = CAT.get((i // 10**8 if cohort == "other_clean" else 0, s), "unknown name")
        out.append((s, c)); agree.append(not h or h[-1][2] == NOW[i])
    print("last event is the current status", round(np.mean(agree), 4))
    pairs["st"], pairs["group"] = zip(*out); return pairs


def fast_diff(t, a, b):
    """Paired pooled AUC difference, 95% interval from resampled projects. Same as jr.run.cluster_diff, from project-by-project pair counts."""
    P = t.project.unique(); pos = [t[(t.project == p) & (t.yy == 1)] for p in P]; neg = [t[(t.project == p) & (t.yy == 0)] for p in P]
    C = np.array([[sum(((u := x[s].to_numpy()[:, None]) > (v := z[s].to_numpy()[None])).sum() * w + (u == v).sum() * w / 2 for s, w in ((a, 1), (b, -1)))
                   for z in neg] for x in pos], float)
    n1, n0 = np.array([len(x) for x in pos]), np.array([len(x) for x in neg])
    W = np.stack([np.bincount(r, minlength=len(P)) for r in np.random.default_rng(jr.SEED).integers(0, len(P), (N_BOOT, len(P)))]).astype(float)
    den = (W @ n1) * (W @ n0); v = np.einsum("bi,ij,bj->b", W, C, W)[den > 0] / den[den > 0]
    return C.sum() / (n1.sum() * n0.sum()), np.percentile(v, 2.5), np.percentile(v, 97.5)


def kind(r):
    if r["group"] in ("missing", "unknown name"):
        return r["group"]
    if r["group"] == "done":
        return "done"
    if HANDED.search(r.st):
        return "handed over"
    return "not started" if r["group"] == "new" else "in progress"


def main():
    A, S = [], []
    for c in SITES:
        p = status_at(c); p["kind"] = p.apply(kind, axis=1); ours = p.status != "resolved"
        for name, m in (("unresolved", ours), ("rolled over", p.status == "rolled"), ("resolved", ~ours)):
            A.append(dict(cohort=c, ours=name, n=int(m.sum()), **p.kind[m].value_counts(normalize=True).round(4).to_dict()))
        print(p[ours].groupby("kind").st.value_counts().groupby(level=0).head(6).to_string())
        p["S1"] = ours & (p.kind != "done"); p["S2"] = p.S1 & (p.kind != "handed over"); p["S0"] = ours
        g = p.groupby("sprint_id")[["S0", "S1", "S2"]].mean()
        d = pd.read_csv(jr.ROOT / "results" / "scores25" / f"{c}.csv").merge(g, left_on="sprint_id", right_index=True)
        for o, cut in (("serious_spillover", .3), ("spillover", 1e-9)):
            t = d[d.outcome == o].reset_index(drop=True)
            for lab in ("S0", "S1", "S2"):
                t["yy"] = (t[lab] >= cut - 1e-9 if cut > .1 else t[lab] > 0).astype(int)
                r = dict(cohort=c, outcome=o, label=lab, n=len(t), rate=t.yy.mean(), same_as_paper=(t.yy == t.y).mean(), model=safe_auc(t.yy, t.model))
                for k in ("open_count", "open_share"):
                    r[k] = safe_auc(t.yy, t[k]); r["d_" + k], r["lo_" + k], r["hi_" + k] = fast_diff(t, "model", k)
                S.append(r)
    A, S = pd.DataFrame(A).fillna(0), pd.DataFrame(S).round(4)
    A.to_csv(jr.ROOT / "results" / "status_label.csv", index=False); S.to_csv(jr.ROOT / "results" / "status_label_auc.csv", index=False)
    print(A.to_string()); print(S.round(3).to_string())


if __name__ == "__main__":
    main()
