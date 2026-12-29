"""A second spillover label built from the team's own action (28 Dec 2026).

The main labels call a committed issue spilled when it is unresolved at the planned end. In open-source projects an
issue is often resolved late for reasons that have nothing to do with the sprint, so that label partly measures when
a project closes tickets. Here a committed issue counts as ROLLED OVER only if it is unresolved at the planned end
AND the team later put it into another sprint (a Sprint-field event after the sprint start adds a sprint other than
this one). An issue with no recorded sprint history cannot be seen as rolled over, so the label errs towards fewer
positives. Per sprint: rollover_ratio = rolled-over committed issues / committed issues;
label_rollover = ratio > 0, label_serious_rollover = ratio >= 0.30.

The planning-time comparisons are then repeated on the two new labels under the time-valid protocol, with the same
features as the main analysis (history features still summarise the resolution-based completion of earlier sprints).
10,000 project resamples, unadjusted.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.rollover      (and data/raw/redhat)
Writes data/<cohort>/rollover_frame.csv and results/<cohort>/tv_rollover.csv, rollover_summary.json.
"""
import json
import zlib
from bisect import bisect_right

import numpy as np
import pandas as pd

import jr
import jr.run as run
import jr.within as jw
from jr import asof
from jr import data as D
from jr.run import PLAN_SETS, cluster_diff, safe_auc
from jr.timevalid import known, roll
from jr.within import boot_diff, per_project, within
import phase2.data as p2d

run.N_BOOT = 10000
jw.N_BOOT = 10000


def ratios(raw, cohort, pairs=None, times=None):
    """Counts per sprint; if a list is passed as pairs, also one (sprint, issue, status) row per committed issue.
    If a dict is passed as times, also per sprint the moment each rolled-over issue was first moved (ns)."""
    sprints = D.load_sprints(raw, modeling_only=True)
    issues = D.load_issues(raw)
    change_log = D.load_change_log(raw, required=True)
    (jira_maps, raw_maps, name_maps), events = D._issue_events(issues, change_log, sprints)
    info = cohort.set_index("sprint_id")[["start_date", "end_date"]]
    start = {s: r.start_date.value for s, r in info.iterrows()}
    end = {s: r.end_date.value for s, r in info.iterrows()}
    ids = set(start)
    acc = {s: [0, 0, 0, 0] for s in ids}  # committed, unresolved at end, rolled over, unresolved with a sprint history
    for issue in issues.itertuples(index=False):
        p = issue.project
        if p not in jira_maps:
            continue
        jm, rm, nm = jira_maps[p], raw_maps[p], name_maps[p]
        ev = events.get(issue.raw_issue_id, [])
        sp_ev = [e for e in ev if D._field_kind(e.field) == "sprint"]
        sp_times = [e.change_date.value for e in sp_ev]
        sp_from = [D._parse_change_sprint_set(e.from_value, e.from_string, jira_map=jm, name_map=nm)[0] for e in sp_ev]
        sp_to = [D._parse_change_sprint_set(e.to_value, e.to_string, jira_map=jm, name_map=nm)[0] for e in sp_ev]
        if sp_ev:
            terminal = sp_to[-1]
            cand = set(terminal)
            for a, b in zip(sp_from, sp_to):
                cand |= a | b
        else:
            terminal = set()
            if not pd.isna(issue.raw_sprint_id):
                key = str(int(float(issue.raw_sprint_id)))
                if key in rm:
                    terminal = {rm[key]}
            cand = set(terminal)
        cand &= ids
        if not cand:
            continue

        def members(t):
            i = bisect_right(sp_times, t)
            return sp_from[i] if i < len(sp_times) else terminal

        created = None if pd.isna(issue.creation_date) else issue.creation_date.value
        resolved = None if pd.isna(issue.resolution_date) else issue.resolution_date.value
        for sid in cand:
            t0 = start[sid]
            if asof.before(issue.raw_issue_id, resolved, t0):
                continue
            if not (sid in members(t0) and (created is None or created <= t0)):
                continue
            a = acc[sid]
            a[0] += 1
            if asof.by(issue.raw_issue_id, resolved, end[sid]):
                if pairs is not None:
                    pairs.append((sid, issue.raw_issue_id, "resolved"))
                continue
            a[1] += 1
            a[3] += int(bool(sp_ev))
            # the team's own action: after the start, a sprint other than this one is added to the issue
            rolled = any(t > t0 and ((b - x) - {sid}) for t, x, b in zip(sp_times, sp_from, sp_to))
            a[2] += int(rolled)
            if times is not None and rolled:
                times.setdefault(sid, []).append(min(t for t, x, b in zip(sp_times, sp_from, sp_to) if t > t0 and ((b - x) - {sid})))
            if pairs is not None:
                pairs.append((sid, issue.raw_issue_id, "rolled" if rolled else "unresolved"))
    return pd.DataFrame([{"sprint_id": s, "ro_committed": v[0], "ro_unresolved": v[1], "ro_rolled": v[2],
                          "ro_unresolved_with_history": v[3]} for s, v in acc.items()])


def main():
    raw = jr.RAW
    asof.load(raw)
    D.use_raw(raw)
    f = pd.read_csv(jr.DATA / "planning_frame.csv", parse_dates=["start_date"])
    info = p2d.load_reconstructed_sprints()[["sprint_id", "start_date", "end_date"]]
    cohort = f[["sprint_id"]].merge(info, on="sprint_id", how="left")
    r = ratios(raw, cohort)
    f = f.merge(r, on="sprint_id", how="left")
    n = f["ro_committed"].clip(lower=1)
    f["rollover_ratio"] = f["ro_rolled"] / n
    ne = f["nonempty"].astype(bool)
    f["label_rollover"] = np.where(ne, (f["rollover_ratio"] > 0).astype(float), np.nan)
    f["label_serious_rollover"] = np.where(ne, (f["rollover_ratio"] >= 0.30).astype(float), np.nan)
    f.to_csv(jr.DATA / "rollover_frame.csv", index=False)
    g = f[ne]
    summ = {"nonempty": int(len(g)),
            "committed_matches_frame": float((g.ro_committed == g.committed_issue_count).mean()),
            "unresolved_ratio_matches_carry": float(((g.ro_unresolved / g.ro_committed.clip(lower=1)) - g.carry_ratio).abs().lt(1e-9).mean()),
            "unresolved_pairs": int(g.ro_unresolved.sum()), "rolled_pairs": int(g.ro_rolled.sum()),
            "share_unresolved_rolled": float(g.ro_rolled.sum() / max(g.ro_unresolved.sum(), 1)),
            "share_unresolved_with_history": float(g.ro_unresolved_with_history.sum() / max(g.ro_unresolved.sum(), 1)),
            "spillover_rate": float(g.label_spillover.mean()), "rollover_rate": float(g.label_rollover.mean()),
            "serious_spillover_rate": float(g.label_serious_spillover.mean()),
            "serious_rollover_rate": float(g.label_serious_rollover.mean()),
            "spearman_ratio": float(g[["carry_ratio", "rollover_ratio"]].corr(method="spearman").iloc[0, 1]),
            "median_carry": float(g.carry_ratio.median()), "median_rollover": float(g.rollover_ratio.median()),
            "sprints_resolving_none": float((g.carry_ratio >= 1).mean()),
            "sprints_rolling_all": float((g.rollover_ratio >= 1).mean())}
    print(json.dumps(summ, indent=1), flush=True)
    (jr.RESULTS / "rollover_summary.json").write_text(json.dumps(summ, indent=1))

    f["known"] = known(f)
    rows = []
    for o, y in (("rollover", "label_rollover"), ("serious_rollover", "label_serious_rollover")):
        fr = f[ne].dropna(subset=[y]).copy(); fr[y] = fr[y].astype(int)
        te, n_all, pap, tv = roll(fr, y, PLAN_SETS, "split_nonempty")
        pp = {k: per_project(te, y, pd.Series(np.asarray(v), index=te.index)) for k, v in tv.items()}
        base = dict(outcome=o, n=len(te), positives=int(te[y].sum()))
        for k in PLAN_SETS:
            rows.append(dict(base, score="GB " + k, auc=safe_auc(te[y], tv[k]), within_auc=within(pp[k]), projects=len(pp[k])))
        for a, b in (("strict+new", "strict"), ("strict+new", "scope"), ("strict", "scope")):
            name = f"tvro_{o}_{a}_{b}"
            d, lo, hi = cluster_diff(te, y, tv[a], tv[b], np.random.default_rng(zlib.crc32(name.encode())))
            wd, wlo, whi, k = boot_diff(pp[a], pp[b], name + "w")
            rows.append(dict(base, score=f"{a} - {b}", delta=d, lo=lo, hi=hi, p=cluster_diff.last_p, w_delta=wd, w_lo=wlo, w_hi=whi, projects=k))
        full = pd.Series(np.asarray(tv["strict+new"]), index=te.index)
        for col in ("committed_issue_count", "carried_in_share", "median_issue_age_days"):
            s = te[col].fillna(0).astype(float)
            name = f"tvro_{o}_{col}"
            d, lo, hi = cluster_diff(te, y, full, s, np.random.default_rng(zlib.crc32(name.encode())))
            pr = per_project(te, y, s)
            wd, wlo, whi, k = boot_diff(pp["strict+new"], pr, name + "w")
            rows.append(dict(base, score="rule " + col, auc=safe_auc(te[y], s), within_auc=within(pr), projects=len(pr),
                             delta=d, lo=lo, hi=hi, p=cluster_diff.last_p, w_delta=wd, w_lo=wlo, w_hi=whi))
        print(pd.DataFrame(rows[-9:]).round(3).to_string(index=False), flush=True)
    pd.DataFrame(rows).round(4).to_csv(jr.RESULTS / "tv_rollover.csv", index=False)


if __name__ == "__main__":
    main()
