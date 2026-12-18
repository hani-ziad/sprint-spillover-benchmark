"""Cross-stage break-even under a fixed warning cost (18 Dec 2026, after external review).

The supplement's decision model: a warning at checkpoint c costs kappa and averts a share e(c) of the failure
cost F, so warning pays above p*(c) = kappa / (e(c) F). jr/robust.py compared stages at a common p*, which
is only right if the warning cost shrinks with e(c). Here kappa and F are fixed. Let p0 = kappa / (e(0) F) be
the planning-time threshold and rho = e(c) / e(0) the share of the early effect a later warning keeps. The
later stage is then scored at its own threshold p0 / rho, and its saving per sprint, in units of e(0) F, is
rho * NB_c(p0 / rho) against NB_0(p0) at planning. Waiting pays where the first exceeds the second.

Same models, split and sprints as jr/robust.py decisions() (per-project split, sprints scored at all stages).

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.decision_fixed
Writes results/<cohort>/decision_fixed.csv (grid) and decision_fixed_summary.csv.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import jr
from jr.data import OUTCOMES
from jr.robust import net_benefit
from jr.run import IN_SETS, PLAN_SETS, PRIMARY_MODEL, fit_predict
from phase2.data import population

RHO = np.round(np.arange(0.30, 1.0001, 0.01), 2)


def main():
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"])
    c = pd.read_csv(jr.DATA / "checkpoint_frame.csv", parse_dates=["start_date"])
    grid, summ = [], []
    for oname in ("serious_spillover", "late_closure"):
        y = OUTCOMES[oname][1]
        ids, sc = None, {}
        for cp in (0.25, 0.5):
            fr = c[c.checkpoint == cp].dropna(subset=[y])
            tr, te = fr[fr.split_nonempty == "train"], fr[fr.split_nonempty == "test"]
            num, proj = IN_SETS["ours"]
            sc[cp] = pd.Series(fit_predict(PRIMARY_MODEL, num, proj, tr, te, y), index=te.sprint_id.values)
            ids = set(te.sprint_id) if ids is None else ids & set(te.sprint_id)
        fr = population(f, "nonempty").dropna(subset=[y])
        tr, te = fr[fr.split_nonempty == "train"], fr[fr.split_nonempty == "test"]
        num, proj = PLAN_SETS["strict+new"]
        sc[0.0] = pd.Series(fit_predict(PRIMARY_MODEL, num, proj, tr, te, y), index=te.sprint_id.values)
        ids = sorted(ids & set(te.sprint_id))
        truth = fr.set_index("sprint_id").loc[ids, y].astype(int).to_numpy()
        for p0 in (0.3, 0.5, 0.7):
            plan = max(net_benefit(truth, sc[0.0].loc[ids].to_numpy(), p0), 0.0)   # never warning scores zero
            base = max(plan, float(truth.mean() - p0), 0.0)                        # best of model, warn-all, silence at planning
            for cp in (0.25, 0.5):
                pays = []
                for rho in RHO:
                    t = p0 / rho
                    late = rho * max(net_benefit(truth, sc[cp].loc[ids].to_numpy(), t), 0.0) if t < 1 else 0.0
                    grid.append({"outcome": oname, "p0": p0, "checkpoint": cp, "rho": rho, "threshold_late": t,
                                 "saving_late": late, "saving_planning": plan, "saving_best_planning": base})
                    pays.append(late > plan + 1e-12)
                pays = np.array(pays)
                # smallest rho from which waiting pays for every larger rho on the grid
                k = len(pays)
                while k > 0 and pays[k - 1]:
                    k -= 1
                summ.append({"outcome": oname, "p0": p0, "checkpoint": cp, "n": len(ids), "nb_planning": plan,
                             "pays_at_rho_1": bool(pays[-1]), "breakeven_rho": float(RHO[k]) if k < len(pays) else np.nan,
                             "share_of_grid_paying": float(pays.mean())})
    pd.DataFrame(grid).to_csv(jr.RESULTS / "decision_fixed.csv", index=False)
    s = pd.DataFrame(summ); s.to_csv(jr.RESULTS / "decision_fixed_summary.csv", index=False)
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
