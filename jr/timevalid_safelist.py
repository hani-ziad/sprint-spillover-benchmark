"""Operating point for the early warning (28 Dec 2026).

ROC-AUC says how well sprints are ranked, not what a team gains. Serious spillover is the common outcome, so the
useful list is the short one: the fifth of open sprints that a score ranks as safest. For the in-sprint model and the
two board rules we report the share of that list that indeed ends without serious spillover (precision of the safe
list) against the base rate, at 25% and 50% of the sprint, on both labels. Ties are broken at random with a fixed
seed. Differences carry 95% intervals from 10,000 resamples of whole projects on fixed predictions. Unadjusted.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid_safelist   (and data/raw/redhat)
Writes results/<cohort>/tv_safelist.csv.
"""
import numpy as np
import pandas as pd

import jr
from jr.data import OUTCOMES
from jr.run import IN_SETS
from jr.timevalid import known, roll
from jr.timevalid_inrule import rules

SHARE, N_BOOT = 0.2, 10000


def safe_precision(y, s, jit):
    k = max(1, int(round(SHARE * len(y))))
    order = np.lexsort((jit, s))[:k]          # lowest score first, random among ties
    return 1.0 - y[order].mean()


def main():
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"]); c["known"] = known(c)
    ro = pd.read_csv(jr.DATA / "rollover_frame.csv", usecols=["sprint_id", "label_serious_rollover"])
    c = c.merge(ro, on="sprint_id", how="left")
    rows = []
    for o, y in (("serious_spillover", OUTCOMES["serious_spillover"][1]), ("serious_rollover", "label_serious_rollover")):
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
            te, n_all, pap, tv = roll(fr, y, {"ours": IN_SETS["ours"]}, "split_nonempty")
            te = te.reset_index(drop=True)
            yy = te[y].to_numpy()
            rng = np.random.default_rng(jr.SEED); jit = rng.random(len(te))
            sc = {"GB ours": np.asarray(tv["ours"], float)}
            for name, s in rules(te).items():
                if name in ("open count", "open share"):
                    sc["rule " + name] = np.asarray(s, float)
            groups = [np.flatnonzero((te.project == p).to_numpy()) for p in te.project.unique()]
            base = 1.0 - yy.mean()
            point = {k: safe_precision(yy, v, jit) for k, v in sc.items()}
            draws = {k: [] for k in sc}
            for _ in range(N_BOOT):
                idx = np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))])
                for k, v in sc.items():
                    draws[k].append(safe_precision(yy[idx], v[idx], jit[idx]))
            dm = np.asarray(draws["GB ours"])
            for k in sc:
                r = dict(outcome=o, checkpoint=cp, score=k, n=len(te), list_size=max(1, int(round(SHARE * len(te)))),
                         base_safe=base, safe_precision=point[k])
                if k != "GB ours":
                    d = dm - np.asarray(draws[k])
                    r.update(gb_minus_rule=point["GB ours"] - point[k], lo=np.quantile(d, .025), hi=np.quantile(d, .975))
                rows.append(r)
            print(pd.DataFrame(rows[-3:]).round(3).to_string(index=False), flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "tv_safelist.csv", index=False)


if __name__ == "__main__":
    main()
