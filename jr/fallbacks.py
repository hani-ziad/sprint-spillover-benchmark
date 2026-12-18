"""Where the replay falls back on the export's final value (18 Dec 2026, after external review).

For every committed issue of every nonempty sprint, three inputs can lack a recorded history:
  sprint       no Sprint change event: the exported sprint is taken as the sprint at the start
  story points an estimate in the export but no Story Points change event: the exported value is used
  resolution   a resolution date in the export but no resolution event: the export's date is used
An issue with no estimate, or one that is still open with no resolution event, needs no fallback.
Writes results/<cohort>/fallbacks.csv (one row per nonempty sprint) and fallbacks_summary.json.

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.fallbacks      (and with data/raw/redhat)
"""
from __future__ import annotations

import json

import pandas as pd

import jr


def main():
    raw = jr.RAW
    f = pd.read_csv(jr.DATA / "planning_frame.csv")
    f = f[f.nonempty]
    ii = pd.read_csv(jr.DATA / "issue_frame.csv")
    ii = ii[ii.sprint_id.isin(f.sprint_id)]
    iss = pd.read_csv(raw / "tawos_issue.csv", usecols=["ID", "Story_Point", "Resolution_Date"], na_values=["NULL"], low_memory=False)
    cl = pd.read_csv(raw / "tawos_change_log.csv", usecols=["Issue_ID", "Field"], low_memory=False)
    fld = cl.Field.astype(str).str.lower().str.strip()
    has_sprint = set(cl[fld == "sprint"].Issue_ID)
    has_sp = set(cl[fld.isin(["story points", "story point"])].Issue_ID)
    rl = pd.read_csv(raw / "tawos_resolution_log.csv", header=None, usecols=[0], names=["issue"])
    has_res = set(pd.to_numeric(rl.issue, errors="coerce").dropna().astype(int))
    m = ii.merge(iss, left_on="issue", right_on="ID", how="left")
    m["fb_sprint"] = ~m.issue.isin(has_sprint)
    m["fb_sp"] = m.Story_Point.notna() & ~m.issue.isin(has_sp)
    m["fb_res"] = m.Resolution_Date.notna() & ~m.issue.isin(has_res)
    m["fb_any"] = m.fb_sprint | m.fb_sp | m.fb_res
    g = m.groupby("sprint_id")[["fb_sprint", "fb_sp", "fb_res", "fb_any"]].mean().reset_index()
    g = g.merge(f[["sprint_id", "project", "split_nonempty"]], on="sprint_id")
    g.to_csv(jr.RESULTS / "fallbacks.csv", index=False)
    te = g[g.split_nonempty == "test"]
    s = {"pairs": int(len(m)), "sprints": int(len(g)), "projects": int(g.project.nunique()), "test_sprints": int(len(te))}
    for k in ("fb_sprint", "fb_sp", "fb_res", "fb_any"):
        s[k + "_pair_share"] = float(m[k].mean())
        s[k + "_sprints_with_any"] = int((g[k] > 0).sum())
        s[k + "_projects_with_any"] = int(g[g[k] > 0].project.nunique())
        s[k + "_test_sprints_free"] = int((te[k] == 0).sum())
    s["test_sprints_free_sprint_and_res"] = int(((te.fb_sprint == 0) & (te.fb_res == 0)).sum())
    (jr.RESULTS / "fallbacks_summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
