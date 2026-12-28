"""Per-project AUC of the model and of the rules with nothing fitted (28 Dec 2026).

For a cohort with few projects the project bootstrap says little, so this lists, for every project with both classes
in its test sprints, the AUC of the model and of each rule, under the same time-valid protocol:
planning (yes-or-no labels): committed issue count against GB Strict+4;
in-sprint at 25% and 50% (serious labels): open count and open share against the GB in-sprint set.
Both labels (unresolved; rolled over). No intervals.

    JR_TAWOS_DIR=data/raw/other JR_EXCLUDE_UNRECORDED=1 python -m jr.per_project
Writes results/<cohort>/per_project.csv.
"""
import numpy as np
import pandas as pd

import jr
from jr.data import OUTCOMES
from jr.run import IN_SETS, PLAN_SETS, safe_auc
from jr.timevalid import known, roll
from jr.timevalid_inrule import rules
from phase2.data import population


def per(te, y, scores, tag, rows):
    for p, g in te.groupby("project"):
        if g[y].nunique() < 2:
            continue
        r = dict(tag, project=p, n=len(g), positives=int(g[y].sum()))
        for k, s in scores.items():
            r[k] = safe_auc(g[y], pd.Series(np.asarray(s), index=te.index).loc[g.index])
        rows.append(r)
    r = dict(tag, project="POOLED", n=len(te), positives=int(te[y].sum()))
    for k, s in scores.items():
        r[k] = safe_auc(te[y], np.asarray(s))
    rows.append(r)


def main():
    ro = pd.read_csv(jr.DATA / "rollover_frame.csv")
    rows = []
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    f = f.merge(ro[["sprint_id", "label_rollover", "label_serious_rollover"]], on="sprint_id", how="left")
    pop, y0 = OUTCOMES["spillover"]
    for name, y in (("spillover", y0), ("rollover", "label_rollover")):
        fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, n_all, pap, tv = roll(fr, y, {"m": PLAN_SETS["strict+new"]}, "split_nonempty")
        per(te, y, {"model": tv["m"], "count": te.committed_issue_count}, dict(stage="planning", outcome=name, checkpoint=0.0), rows)
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    c = c.merge(ro[["sprint_id", "label_rollover", "label_serious_rollover"]], on="sprint_id", how="left")
    for name, y in (("spillover", y0), ("rollover", "label_rollover"),
                    ("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, {"m": IN_SETS["ours"]}, "split_nonempty")
            rl = rules(te)
            per(te, y, {"model": tv["m"], "open_count": rl["open count"], "open_share": rl["open share"]},
                dict(stage="in-sprint", outcome=name, checkpoint=cp), rows)
    out = pd.DataFrame(rows).round(4)
    out.to_csv(jr.RESULTS / "per_project.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
