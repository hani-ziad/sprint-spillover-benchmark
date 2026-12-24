"""The twelve main comparisons of jr/timevalid_main.py under the other two learners (24 Dec 2026, after an
outside review asked whether the Red Hat result depends on gradient boosting).

Same protocol, test sprints, feature sets, 10,000 project resamples and Holm adjustment over the twelve as
jr/timevalid_main.py; only the learner changes (logistic regression, random forest; settings as in
phase2.models.make_classifier). Gradient boosting is read from tv_main.csv, not rerun. Fixed before the run:
the comparison family is the paper's twelve, no tuning, no selection of learners by result.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_learners     TAWOS
    JR_TAWOS_DIR=data/raw/redhat    JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_learners     Red Hat
Writes results/<cohort>/tv_learners.csv.
"""
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd

import jr
from jr import run
from jr.data import OUTCOMES
from jr.run import IN_SETS, PLAN_SETS, cluster_diff, fit_predict, safe_auc
from jr.timevalid import MIN_TRAIN, known
from jr.timevalid_main import holm
from jr.within import boot_diff, per_project
from jr import within as _w
from phase2.data import population

OUT = ("spillover", "serious_spillover")
LEARNERS = {"logreg": "Logistic regression", "random_forest": "Random forest"}


def roll(fr, y, sets, split, model):
    tr_all, te_all = fr[fr[split] == "train"], fr[fr[split] == "test"]
    q = te_all.start_date.dt.to_period("Q")
    tv, kept = {k: [] for k in sets}, []
    for per in sorted(q.unique()):
        te = te_all[q == per]
        tr = tr_all[tr_all.known < per.start_time]
        if len(tr) < MIN_TRAIN or tr[y].nunique() < 2:
            continue
        kept.append(te.index)
        for k, (num, proj) in sets.items():
            tv[k].append(pd.Series(fit_predict(model, num, proj, tr, te, y), index=te.index))
    te = te_all.loc[np.concatenate(kept)]
    return te, {k: pd.concat(v) for k, v in tv.items()}


def main():
    run.N_BOOT = 10_000
    _w.N_BOOT = 10_000
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"]); f["known"] = known(f)
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ctx_num, ctx_proj = PLAN_SETS["strict+new"]
    wk = [x for x in IN_SETS["worki"][0] if x not in ctx_num]
    in_sets = {"ours": IN_SETS["ours"], "ctx+worki": (list(ctx_num) + wk, ctx_proj), "choet": IN_SETS["choet"]}
    out = []
    for model, mname in LEARNERS.items():
        rows = []

        def add(rq, stage, o, cp, te, tv, y, a, b):
            name = f"tvlearn_{model}_{rq}_{o}_{cp}"
            r = dict(model=mname, rq=rq, stage=stage, outcome=o, checkpoint=cp, comparison=f"{a} - {b}", n=len(te),
                     auc_a=safe_auc(te[y], tv[a]), auc_b=safe_auc(te[y], tv[b]))
            r["delta"], r["lo"], r["hi"] = cluster_diff(te, y, tv[a], tv[b], np.random.default_rng(zlib.crc32(name.encode())))
            r["p"] = cluster_diff.last_p
            pa, pb = per_project(te, y, tv[a]), per_project(te, y, tv[b])
            r["w_delta"], r["w_lo"], r["w_hi"], r["projects"] = boot_diff(pa, pb, name + "w")
            rows.append(r); print(mname, rq, o, cp, round(r["delta"], 3), round(r["lo"], 3), round(r["p"], 4), flush=True)

        for o in OUT:
            pop, y = OUTCOMES[o]
            fr = population(f, pop).dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, tv = roll(fr, y, PLAN_SETS, "split_nonempty", model)
            add("RQ1", "planning", o, np.nan, te, tv, y, "strict+new", "strict")
            add("RQ4", "planning", o, np.nan, te, tv, y, "strict+new", "scope")
        for o in OUT:
            y = OUTCOMES[o][1]
            for cp in (0.25, 0.5):
                fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
                te, tv = roll(fr, y, in_sets, "split_nonempty", model)
                add("RQ2", "insprint", o, cp, te, tv, y, "ours", "ctx+worki")
                add("RQ3", "insprint", o, cp, te, tv, y, "ours", "choet")
        d = pd.DataFrame(rows).sort_values(["rq", "outcome", "checkpoint"], ascending=[True, False, True]).reset_index(drop=True)
        d["p_holm"] = holm(d.p)
        out.append(d)
        pd.concat(out).to_csv(jr.RESULTS / "tv_learners.csv", index=False)
    print(pd.concat(out)[["model", "rq", "outcome", "checkpoint", "delta", "lo", "hi", "p_holm", "w_lo"]].round(3).to_string())


if __name__ == "__main__":
    main()
