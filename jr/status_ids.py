"""Committed issues of the test sprints, for the status check (SELECTION.md, addendum 4). Run per cohort with JR_TAWOS_DIR set.
Writes data/raw/status/pairs_<cohort>.csv (sprint, issue, key, our status)."""
import pandas as pd
import jr
from jr import asof, data as D
from jr.rollover import ratios
import phase2.data as p2d
raw = jr.RAW; asof.load(raw); D.use_raw(raw)
f = pd.read_csv(jr.DATA / "planning_frame.csv", usecols=["sprint_id", "project", "nonempty", "split_nonempty"])
f = f[f.nonempty.astype(bool)]
if "mongodb" not in jr.DATA.name:
    f = f[f.split_nonempty == "test"]
info = p2d.load_reconstructed_sprints()[["sprint_id", "start_date", "end_date"]]
pairs = []; ratios(raw, f[["sprint_id"]].merge(info, on="sprint_id"), pairs)
p = pd.DataFrame(pairs, columns=["sprint_id", "issue_id", "status"]).merge(info, on="sprint_id").merge(f[["sprint_id", "project"]], on="sprint_id")
iss = pd.read_csv(raw / "tawos_issue.csv", usecols=["ID", "Issue_Key"]).rename(columns={"ID": "issue_id", "Issue_Key": "key"}).astype(str)
p = p.astype({"issue_id": str}).merge(iss, on="issue_id")
o = jr.ROOT / "data" / "raw" / "status"; o.mkdir(exist_ok=True); p.to_csv(o / f"pairs_{jr.DATA.name}.csv", index=False)
print(jr.DATA.name, len(p), p.issue_id.nunique(), p.sprint_id.nunique(), p.status.value_counts().to_dict())
