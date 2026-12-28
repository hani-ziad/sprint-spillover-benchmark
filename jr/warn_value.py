"""Would a warning have helped? Net benefit of stepping in at 25% of the sprint, simulated on past sprints (addendum 4 B).

    python -m jr.save_scores tawos_all_clean redhat_clean mongodb_clean && python -m jr.warn_value
Writes results/warn_value.csv (per 100 sprints; intervals from 10,000 project resamples on fixed predictions).
"""
import numpy as np
import pandas as pd

import jr

T, B = (.5, .6, .7, .8, .9), 10000


def main():
    rows = []
    for c in ("tawos_all_clean", "redhat_clean", "mongodb_clean", "confirm2_clean"):
        d = pd.read_csv(jr.ROOT / "results" / "scores25" / f"{c}.csv"); d = d[d.outcome == "serious_spillover"]
        y = d.y.to_numpy(); P = d.project.unique(); G = np.array([(d.project == p).to_numpy() for p in P])
        W = np.stack([np.bincount(r, minlength=len(P)) for r in np.random.default_rng(jr.SEED).integers(0, len(P), (B, len(P)))])
        n = W @ G.sum(1)
        for t in T:
            w = t / (1 - t); gain = {}
            for k, a in (("model", d.model >= t), ("open count", d.open_count_p >= t), ("open share", d.open_share_p >= t), ("always", y >= 0), ("never", y < 0)):
                a = np.asarray(a); gain[k] = 100 * a * np.where(y == 1, 1., -w)
            nb = {k: v.mean() for k, v in gain.items()}; bs = {k: (W @ (G @ v)) / n for k, v in gain.items()}
            best = max((k for k in nb if k != "model"), key=nb.get); a = np.asarray(d.model >= t)
            r = dict(cohort=c, t=t, n=len(d), base=y.mean(), model_warns=a.mean(), wrong_warnings=((y == 0) & a).sum(), missed=((y == 1) & ~a).sum(), **{"nb_" + k: v for k, v in nb.items()}, best_other=best)
            for k in ("open count", "open share", "always", best):
                q = np.quantile(bs["model"] - bs[k], (.025, .975)); m = "best" if k == best else k
                r.update({f"d_{m}": nb["model"] - nb[k], f"lo_{m}": q[0], f"hi_{m}": q[1]})
                if k == best:
                    r.update({f"d_{k}": nb["model"] - nb[k], f"lo_{k}": q[0], f"hi_{k}": q[1]})
            rows.append(r)
    r = pd.DataFrame(rows).round(3); r.to_csv(jr.ROOT / "results" / "warn_value.csv", index=False)
    print(r[["cohort", "t", "base", "model_warns", "nb_model", "nb_open count", "nb_open share", "nb_always", "best_other", "d_best", "lo_best", "hi_best"]].to_string())


if __name__ == "__main__":
    main()
