"""No-model rules and within-project scores for serious spillover at planning time (time-valid protocol).

Writes results/<cohort>/tv_rule.csv. One row per score: the three GB feature sets and three single-column
rules (carried-in share, median issue age, committed issue count), each with its pooled AUC, its
pair-weighted within-project AUC and, for the rules, the paired difference "GB strict+new minus rule"
with a 95% project-cluster interval, pooled and within project (10,000 draws, unadjusted).
"""
import numpy as np
import pandas as pd

import jr
import jr.run as run
from jr.data import OUTCOMES
from jr.run import PLAN_SETS, safe_auc, cluster_diff
from jr.timevalid import known, roll
import jr.within as jw
from jr.within import boot_diff, per_project, within
from phase2.data import population

run.N_BOOT = 10000
jw.N_BOOT = 10000
RULES = ["carried_in_share", "median_issue_age_days", "committed_issue_count"]


def main():
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"])
    f["known"] = known(f)
    sets = {k: PLAN_SETS[k] for k in ("scope", "strict", "strict+new")}
    rows = []
    for outcome in ("spillover", "serious_spillover"):
        pop, y = OUTCOMES[outcome]
        fr = population(f, pop).dropna(subset=[y]).copy()
        fr[y] = fr[y].astype(int)
        te, _, _, tv = roll(fr, y, sets, "split_nonempty")
        full = pd.Series(np.asarray(tv["strict+new"]), index=te.index)
        for k in sets:
            s = pd.Series(np.asarray(tv[k]), index=te.index)
            pp = per_project(te, y, s)
            rows.append({"outcome": outcome, "score": "GB " + k, "n": len(te), "auc": safe_auc(te[y], s),
                         "within_auc": within(pp), "projects": len(pp)})
        for col in RULES:
            s = te[col].fillna(0).astype(float)
            d, lo, hi = cluster_diff(te, y, full, s, np.random.default_rng(jr.SEED))
            pp = per_project(te, y, s)
            wd, wlo, whi, _ = boot_diff(per_project(te, y, full), pp, f"tv_rule_{outcome}_{col}_w")
            rows.append({"outcome": outcome, "score": "rule " + col, "n": len(te), "auc": safe_auc(te[y], s),
                         "within_auc": within(pp), "projects": len(pp), "gb_minus_rule": d, "lo": lo, "hi": hi,
                         "p": cluster_diff.last_p, "w_gb_minus_rule": wd, "w_lo": wlo, "w_hi": whi})
    out = pd.DataFrame(rows).round(4)
    out.to_csv(jr.RESULTS / "tv_rule.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
