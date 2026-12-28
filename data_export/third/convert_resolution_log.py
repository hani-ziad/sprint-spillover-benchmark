"""Resolution events of the third cohort -> data/raw/other/tawos_resolution_log.csv (28 Dec 2026).

Same site order and id offsets as merge_pulls.py (ONAP 0, SonarSource 1, Percona 2), same UTC times as convert_jira.py,
same layout as the other cohorts: issue, field, from, to, time; no header.
    python data_export/third/convert_resolution_log.py onap_res.json sonar_res.json percona_res.json
"""
import json, sys
from pathlib import Path
import pandas as pd

RAW = "data/raw/other"
if sys.argv[1] == "--raw":      # another cohort folder, e.g. --raw data/raw/mongodb mongodb_res.json
    RAW = sys.argv[2]; del sys.argv[1:3]
rows = []
for n, p in enumerate(sys.argv[1:]):
    d = json.loads(Path(p).read_text()); assert not d["errors"], d["errors"][:5]
    rows += [(int(i) + n * 100_000_000, "resolution", a or "", b or "", t) for i, a, b, t in d["log"]]
    print(d["origin"], d["issues"] if isinstance(d["issues"], int) else len(d["issues"]), "issues", len(d["log"]), "events")
f = pd.DataFrame(rows, columns=["i", "f", "a", "b", "t"])
f["t"] = pd.to_datetime(f.t, utc=True).dt.tz_convert(None).dt.strftime("%Y-%m-%d %H:%M:%S")
iss = pd.read_csv(RAW + "/tawos_issue.csv", usecols=["ID", "Resolution_Date"])
f = f[f.i.isin(set(iss.ID))].sort_values(["i", "t"], kind="stable")
f.to_csv(RAW + "/tawos_resolution_log.csv", index=False, header=False)
last = f.groupby("i").last(); m = iss.set_index("ID").join(last)
has = m.b.notna(); ok = (m.b[has].str.strip() != "") == m.Resolution_Date[has].notna()
same = (pd.to_datetime(m.Resolution_Date) - pd.to_datetime(m.t)).abs().dt.total_seconds() < 120
print("issues with a log", int(has.sum()), "| final state agrees with the export", round(ok.mean(), 4),
      "| resolved now, last event is the export date", round(same[has & m.Resolution_Date.notna()].mean(), 4),
      "| resolved in the export with no event", int((m.Resolution_Date.notna() & ~has).sum()),
      "| resolved more than once", int((f[f.b != ""].groupby("i").size() > 1).sum()))
