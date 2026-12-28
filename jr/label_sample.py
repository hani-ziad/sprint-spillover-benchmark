"""Blind sample for the hand check of the two labels (28 Dec 2026).

Draws committed issue-sprint pairs from the two cohorts whose Jira sites are still public (Red Hat: 100, third cohort:
50), each 40% rolled over, 27% unresolved but not rolled over, 33% resolved by the planned end, at most two pairs per
sprint, one per issue. Raters see only the issue link, the sprint name and its planned dates; the key stays apart.

    python -m jr.label_sample <cohort raw dir> ...   run once per cohort with JR_TAWOS_DIR set, then "merge"
"""
import sys

import numpy as np
import pandas as pd

import jr
from jr import asof, data as D
from jr.rollover import ratios
import phase2.data as p2d

HOST = {"RH": "https://redhat.atlassian.net", "ONAP": "https://lf-onap.atlassian.net",
        "SonarSource": "https://sonarsource.atlassian.net", "Percona": "https://perconadev.atlassian.net"}
N = {"redhat_clean": 100, "other_clean": 50}
OUT = jr.ROOT / "label_check"


def draw():
    raw = jr.RAW; asof.load(raw); D.use_raw(raw)
    f = pd.read_csv(jr.DATA / "planning_frame.csv", usecols=["sprint_id", "project", "nonempty"])
    f = f[f.nonempty.astype(bool)]
    info = p2d.load_reconstructed_sprints()[["sprint_id", "start_date", "end_date"]]
    pairs = []; ratios(raw, f[["sprint_id"]].merge(info, on="sprint_id"), pairs)
    p = pd.DataFrame(pairs, columns=["sprint_id", "issue_id", "status"]).merge(info, on="sprint_id").merge(f[["sprint_id", "project"]], on="sprint_id")
    iss = pd.read_csv(raw / "tawos_issue.csv", usecols=["ID", "Issue_Key"]).rename(columns={"ID": "issue_id", "Issue_Key": "key"})
    p["issue_id"] = p.issue_id.astype(str); iss["issue_id"] = iss.issue_id.astype(str)
    p = p.merge(iss, on="issue_id")
    sp = pd.read_csv(raw / "tawos_sprint.csv", usecols=["JiraID", "Name", "Project_Name"])
    sp["pid"] = sp.Project_Name + "__" + sp.JiraID.astype(str); sp = sp.drop_duplicates("pid")
    p = p.merge(sp[["pid", "Name"]], left_on="sprint_id", right_on="pid", how="left")
    print(p.status.value_counts(normalize=True).round(3).to_dict(), "names missing", p.Name.isna().mean())
    p = p.sample(frac=1, random_state=jr.SEED).drop_duplicates("issue_id")
    p = p[p.groupby("sprint_id").cumcount() < 2]
    n = N[jr.DATA.name]; k = {"rolled": round(.4 * n), "resolved": round(.33 * n)}; k["unresolved"] = n - sum(k.values())
    s = pd.concat([p[p.status == a].head(m) for a, m in k.items()])
    host = s.project.map(lambda x: HOST["RH"] if x.startswith("Red Hat") else HOST[x.split()[0]])
    s = s.assign(link=host + "/browse/" + s.key, cohort=jr.DATA.name)
    OUT.mkdir(exist_ok=True)
    s[["cohort", "project", "key", "link", "Name", "start_date", "end_date", "status", "sprint_id"]].to_csv(OUT / f"draw_{jr.DATA.name}.csv", index=False)
    print(s.groupby(["project", "status"]).size().unstack(fill_value=0))


def merge():
    s = pd.concat([pd.read_csv(OUT / f"draw_{c}.csv") for c in N]).sample(frac=1, random_state=7).reset_index(drop=True)
    s.insert(0, "no", np.arange(1, len(s) + 1))
    s.to_csv(OUT / "KEY_do_not_open_before_rating.csv", index=False)
    b = s[["no", "key", "link", "Name", "start_date", "end_date"]].rename(columns={"Name": "sprint"})
    for c in ("start_date", "end_date"):
        b[c] = b[c].astype(str).str[:10]
    b.to_csv(OUT / "blind_sheet.csv", index=False); print(len(b)); print(b.head())


def rekey():
    """Recompute the hidden status of the drawn pairs after the resolution log of a cohort was added (rows unchanged)."""
    raw = jr.RAW; asof.load(raw); D.use_raw(raw)
    k = pd.read_csv(OUT / "KEY_do_not_open_before_rating.csv")
    f = pd.read_csv(jr.DATA / "planning_frame.csv", usecols=["sprint_id", "nonempty"]); f = f[f.nonempty.astype(bool)]
    info = p2d.load_reconstructed_sprints()[["sprint_id", "start_date", "end_date"]]
    pairs = []; ratios(raw, f[["sprint_id"]].merge(info, on="sprint_id"), pairs)
    iss = pd.read_csv(raw / "tawos_issue.csv", usecols=["ID", "Issue_Key"]).astype({"ID": str}).set_index("ID").Issue_Key
    m = {(a, iss.get(str(b))): c for a, b, c in pairs}
    here = k.cohort == jr.DATA.name
    new = [m.get((a, b), "not committed") for a, b in zip(k.sprint_id[here], k.key[here])]
    print("changed", int((k.status[here] != new).sum()), "of", int(here.sum())); print(pd.crosstab(k.status[here], pd.Series(new, index=k.index[here])))
    k.loc[here, "status"] = new; k.to_csv(OUT / "KEY_do_not_open_before_rating.csv", index=False)


if __name__ == "__main__":
    {"merge": merge, "rekey": rekey}.get((sys.argv[1:] or [""])[0], draw)()
