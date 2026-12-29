"""Rollover labels of training sprints as they stood at the cutoff of the test quarter (SELECTION.md, addendum 9).

jr.run.fit_predict and the logistic regressions of jr.simple_model call at_cutoff() before fitting. Only the two rollover labels change; the
moves come from data/<cohort>/roll_times.csv (jr.roll_times). Calls whose test sprints span several quarters are the old per-project split and stay as they were.
"""
from functools import lru_cache
import numpy as np
import pandas as pd
import jr

CUT = {"label_rollover": 1e-12, "label_serious_rollover": .30}


@lru_cache(1)
def table():
    M, N = {}, {}
    for c in ("tawos_all_clean", "redhat_clean", "other_clean"):
        d = jr.ROOT / "data" / c; t = pd.read_csv(d / "roll_times.csv", parse_dates=["moved"])
        M.update({s: np.sort(g.values.astype("datetime64[ns]")) for s, g in t.groupby("sprint_id").moved}); n = pd.read_csv(d / "rollover_frame.csv", usecols=["sprint_id", "ro_committed"]); N.update(zip(n.sprint_id, n.ro_committed))
    return M, N


def at_cutoff(a, t, y):
    if y not in CUT: return a
    q = t.start_date.dt.to_period("Q").unique()
    if len(q) != 1: return a
    M, N = table(); cut = np.datetime64(q[0].start_time); miss = [s for s in a.sprint_id.unique() if s not in N]; assert not miss, miss[:3]
    k = np.array([np.searchsorted(M[s], cut) if s in M else 0 for s in a.sprint_id]); n = np.array([max(N[s], 1) for s in a.sprint_id])
    return a.assign(**{y: (k / n >= CUT[y]).astype(int)})
