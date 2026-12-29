"""When was each rolled-over issue first moved to another sprint? (check of label availability, 29 Dec 2026)

    JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1 python -m jr.roll_times      (and data/raw/redhat, data/raw/other)
Writes data/<cohort>/roll_times.csv: one row per rolled-over committed issue.
"""
import pandas as pd
import jr
from jr import asof, data as D
from jr.rollover import ratios
import phase2.data as p2d

asof.load(jr.RAW); D.use_raw(jr.RAW)
f = pd.read_csv(jr.DATA / "rollover_frame.csv", parse_dates=["start_date"])
info = p2d.load_reconstructed_sprints()[["sprint_id", "start_date", "end_date"]]
T = {}; r = ratios(jr.RAW, f[["sprint_id"]].merge(info, on="sprint_id", how="left"), times=T)
m = f.merge(r, on="sprint_id", suffixes=("", "_new")); assert (m.ro_rolled.fillna(0) == m.ro_rolled_new).all()
x = pd.DataFrame([(s, pd.Timestamp(t)) for s, v in T.items() for t in v], columns=["sprint_id", "moved"]); assert len(x) == r.ro_rolled.sum()
x.to_csv(jr.DATA / "roll_times.csv", index=False)
f["closed"] = f.start_date + pd.to_timedelta(f.sprint_length_days + f.late_days.clip(lower=0).fillna(0), unit="D")
d = (x.merge(f[["sprint_id", "closed"]], on="sprint_id").pipe(lambda z: z.moved - z.closed).dt.total_seconds() / 86400)
print(jr.DATA.name, len(d), {f"within {k} days": round((d <= k).mean(), 3) for k in (0, 1, 7, 30, 90, 365)})
