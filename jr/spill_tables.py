"""Spillover-only versions of the main-text tables, the answers table and its counts.

    python -m jr.spill_tables         (after python -m jr.tables and python -m jr.split_tables)

The paper reports the two spillover labels in the main text. The full tables, with late closure, seriously
late and scope churn, go to the supplementary material unchanged. This script filters the generated tables
by outcome, writes paper/tables/<name>_sp.tex, builds the answers table (paper/tables/answers.tex) from
results/<cohort>/hypotheses.csv, and writes its counts to paper/tables/answernums.tex.

The Holm adjustment is kept over all 22 comparisons of the study, the late labels included, so the main text
does not gain significance by reporting fewer comparisons.
"""
from __future__ import annotations

import re

import pandas as pd

import jr

T = jr.ROOT / "paper" / "tables"
KEEP = ("Spillover", "Serious spillover")
NAMES = {"spillover": "Spillover", "serious_spillover": "Serious spillover"}
RQ = {"H1": "RQ1", "H2": "RQ2", "H3": "RQ3", "H4": "RQ4"}


def _cells(line):
    return [c.strip() for c in line.rstrip().rstrip("\\").split("&")]


def by_first(name, out):
    """Rows grouped by the label in the first column (carried down over blank first cells)."""
    keep, cur = [], None
    for line in (T / f"{name}.tex").read_text().splitlines():
        if not line.strip() or line.strip().startswith("\\"):
            continue
        first = _cells(line)[0]
        if first:
            cur = first
        if cur in KEEP:
            keep.append(line)
    assert keep, name
    (T / f"{out}.tex").write_text("\n".join(keep) + "\n")


def by_second(name, out):
    """Rows whose second column names a spillover label; the first column (the comparison) is carried down
    and written again on the first kept row of each block."""
    rows, cur = [], None
    for line in (T / f"{name}.tex").read_text().splitlines():
        if not line.strip() or line.strip().startswith("\\"):
            continue
        c = _cells(line)
        if c[0]:
            cur = c[0]
        if c[1].split(",")[0] in KEEP:
            rows.append((cur, c[1:]))
    out_lines, prev = [], None
    for comp, rest in rows:
        out_lines.append(" & ".join([(comp.replace(" (H4)", "") if comp != prev else "")] + rest) + " \\\\")
        prev = comp
    (T / f"{out}.tex").write_text("\n".join(out_lines) + "\n")


def d3(x):
    s = f"{x:+.3f}"
    return "0.000" if s in ("+0.000", "-0.000") else s.replace("-", "$-$")


def ci(lo, hi):
    return f"[{d3(lo)}, {d3(hi)}]"


HOLD = lambda lo: round(float(lo), 3) > 0      # an interval that ends at 0.000 does not count as above zero
TVMAP = {"H1": ("planning", "strict+new - strict"), "H2": ("insprint", "ours - worki"),
         "H3": ("insprint", "ours - choet"), "H4": ("planning", "strict+new - scope")}


def _tv(cohort):
    R = jr.ROOT / "results" / cohort
    d = pd.concat([pd.read_csv(R / "timevalid_diff.csv"), pd.read_csv(R / "timevalid_rq3_diff.csv").assign(stage="insprint")])
    d = d[d.protocol == "time-valid"]

    def low(h, outcome, cp):
        st, comp = TVMAP[h]
        q = d[(d.stage == st) & (d.outcome == outcome) & (d.comparison == comp)]
        q = q[q.checkpoint.isna()] if pd.isna(cp) else q[q.checkpoint == cp]
        assert len(q) == 1, (cohort, h, outcome, cp, len(q))
        return float(q.p_low.iloc[0])
    return low


def answers():
    """The primary display: the twelve main comparisons under the time-valid protocol (jr/timevalid_main.py)."""
    key = ["rq", "outcome", "checkpoint"]
    t = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "tv_main.csv")
    r = pd.read_csv(jr.ROOT / "results" / "redhat_clean" / "tv_main.csv")
    m = t.merge(r, on=key, suffixes=("", "_r"))
    assert len(m) == 12
    mark = lambda lo: "$\\checkmark$" if HOLD(lo) else ""
    pv = lambda p: "$<$0.001" if p < 0.001 else f"{p:.3f}"
    rows, prev = [], None
    for x in m.itertuples():
        if prev is not None and x.rq != prev:
            rows.append("\\midrule")
        lab = NAMES[x.outcome] + ("" if pd.isna(x.checkpoint) else f", {int(x.checkpoint * 100)}\\%")
        rows.append(f"{x.rq if x.rq != prev else ''} & {lab} & {d3(x.delta)} & {ci(x.lo, x.hi)} & {pv(x.p_holm)} & {mark(x.w_lo)}"
                    f" & {d3(x.delta_r)} & {ci(x.lo_r, x.hi_r)} & {pv(x.p_holm_r)} & {mark(x.w_lo_r)} \\\\")
        prev = x.rq
    (T / "answers.tex").write_text("\n".join(rows) + "\n")
    m.to_csv(jr.RESULTS / "answers_main.csv", index=False)
    ht, hr = m.lo.map(HOLD), m.lo_r.map(HOLD)
    st, sr = m.p_holm < 0.05, m.p_holm_r < 0.05
    n_all = len(pd.read_csv(jr.RESULTS / "hypotheses.csv"))
    nums = {
        "NAll": n_all,                       # the earlier family on the per-project split (supplement)
        "NMain": len(m),
        "NHoldMainT": int(ht.sum()), "NHoldMainR": int(hr.sum()), "NHoldMainBoth": int((ht & hr).sum()),
        "NHoldMainHolmT": int(st.sum()), "NHoldMainHolmR": int(sr.sum()), "NHolmBoth": int((st & sr).sum()),
        "NHolmWithinR": int((sr & m.w_lo_r.map(HOLD)).sum()), "NHolmWithinT": int((st & m.w_lo.map(HOLD)).sum()),
        "NSplitT": int((m.s_lo.map(HOLD)).sum()), "NSplitR": int((m.s_lo_r.map(HOLD)).sum()),
        "NHolmSplitR": int((sr & m.s_lo_r.map(HOLD)).sum()), "NHolmSplitT": int((st & m.s_lo.map(HOLD)).sum()),
    }
    words = {0: "None", 1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight",
             9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}
    body = "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in nums.items())
    body += "\n" + "\n".join(f"\\newcommand{{\\{k}W}}{{{words.get(v, v)}}}" for k, v in nums.items()) + "\n"
    (T / "answernums.tex").write_text(body)
    hy = (T / "hypotheses.tex").read_text()
    hy = re.sub(r"\bH([1-4])\b", r"RQ\1", hy)
    (T / "hypotheses_rq.tex").write_text(hy)
    return nums


def matched():
    """RQ2 with the same planning context in both arms (jr/timevalid_rq2.py), time-valid protocol, pooled."""
    d = {c: pd.read_csv(jr.ROOT / "results" / f / "timevalid_rq2_diff.csv") for c, f in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
    comps = ("ours - ctx+worki", "ctx+worki - ctx", "ours - ctx")
    rows, n = [], {}
    for o in NAMES:
        for cp in (0.25, 0.5):
            cells = []
            for c in "TR":
                for comp in comps:
                    q = d[c][(d[c].protocol == "time-valid") & (d[c].outcome == o) & (d[c].checkpoint == cp) & (d[c].comparison == comp)].iloc[0]
                    cells.append(f"{d3(q.pooled_delta)} {ci(q.p_low, q.p_high)}")
            rows.append(f"{NAMES[o]}, {int(cp * 100)}\\% & " + " & ".join(cells) + " \\\\")
    (T / "matched_rq2.tex").write_text("\n".join(rows) + "\n")
    for c in "TR":
        q = d[c][d[c].outcome.isin(NAMES)]
        for comp, key in (("ours - ctx+worki", "Prog"), ("ctx+worki - ctx", "Shape")):
            tv = q[(q.protocol == "time-valid") & (q.comparison == comp)].sort_values(["outcome", "checkpoint"])
            pp = q[(q.protocol == "paper") & (q.comparison == comp)].sort_values(["outcome", "checkpoint"])
            n[f"M{key}Tv{c}"] = int(tv.p_low.map(HOLD).sum())
            n[f"M{key}Two{c}"] = int((tv.p_low.map(HOLD).values & pp.p_low.map(HOLD).values).sum())
            n[f"M{key}Min{c}"], n[f"M{key}Max{c}"] = d3(tv.pooled_delta.min()), d3(tv.pooled_delta.max())
    with open(T / "answernums.tex", "a") as f:
        f.write("\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in n.items()) + "\n")
    return n


def export_vs_asof():
    """Supplement: the twelve main comparisons on the frames of the export rule (last resolution date) and on
    the frames rebuilt from the replayed resolution state, time-valid protocol, pooled."""
    key = ["rq", "outcome", "checkpoint"]
    out, n = {}, {}
    for c, f in (("T", "tawos_all_clean"), ("R", "redhat_clean")):
        new = pd.read_csv(jr.ROOT / "results" / f / "tv_main.csv")
        E = jr.ROOT / "results" / (f + "_export")
        tv = pd.read_csv(E / "timevalid_diff.csv"); tv = tv[(tv.protocol == "time-valid") & (tv.stage == "planning")]
        q2 = pd.read_csv(E / "timevalid_rq2_diff.csv"); q2 = q2[q2.protocol == "time-valid"]
        q3 = pd.read_csv(E / "timevalid_rq3_diff.csv"); q3 = q3[q3.protocol == "time-valid"]
        old = []
        for x in new.itertuples():
            src = {"RQ1": tv, "RQ4": tv, "RQ2": q2, "RQ3": q3}[x.rq]
            q = src[(src.outcome == x.outcome) & (src.comparison == x.comparison)]
            q = q[q.checkpoint.isna()] if pd.isna(x.checkpoint) else q[q.checkpoint == x.checkpoint]
            assert len(q) == 1, (c, x.rq, x.outcome, x.checkpoint, len(q))
            old.append((float(q.pooled_delta.iloc[0]), float(q.p_low.iloc[0]), float(q.p_high.iloc[0])))
        new = new.assign(e_delta=[o[0] for o in old], e_lo=[o[1] for o in old], e_hi=[o[2] for o in old])
        out[c] = new
        n[f"Xe{c}"] = int(new.e_lo.map(HOLD).sum()); n[f"Xa{c}"] = int(new.lo.map(HOLD).sum())
        n[f"Xlost{c}"] = int((new.e_lo.map(HOLD) & ~new.lo.map(HOLD)).sum()); n[f"Xgain{c}"] = int((~new.e_lo.map(HOLD) & new.lo.map(HOLD)).sum())
    rows, prev = [], None
    for xt, xr in zip(out["T"].itertuples(), out["R"].itertuples()):
        if prev is not None and xt.rq != prev:
            rows.append("\\midrule")
        lab = NAMES[xt.outcome] + ("" if pd.isna(xt.checkpoint) else f", {int(xt.checkpoint * 100)}\\%")
        rows.append(f"{xt.rq if xt.rq != prev else ''} & {lab} & {d3(xt.e_delta)} {ci(xt.e_lo, xt.e_hi)} & {d3(xt.delta)} {ci(xt.lo, xt.hi)}"
                    f" & {d3(xr.e_delta)} {ci(xr.e_lo, xr.e_hi)} & {d3(xr.delta)} {ci(xr.lo, xr.hi)} \\\\")
        prev = xt.rq
    (T / "export_vs_asof.tex").write_text("\n".join(rows) + "\n")
    pd.concat([out["T"].assign(cohort="T"), out["R"].assign(cohort="R")]).to_csv(jr.RESULTS / "export_vs_asof.csv", index=False)
    with open(T / "answernums.tex", "a") as f:
        f.write("\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in n.items()) + "\n")
    return n


def bands():
    """Supplement: own model minus borrowed model by length of team history (jr/coldstart.py)."""
    T_ = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "coldstart_diff.csv")
    R_ = pd.read_csv(jr.ROOT / "results" / "redhat_clean" / "coldstart_diff.csv")
    rows = []
    for o in NAMES:
        first = True
        for k in ("20-39", "40-79", "80+", "all"):
            cells = []
            for d in (T_, R_):
                q = d[(d.comparison == "own - borrowed") & (d.outcome == o) & (d.k == k)]
                cells.append(f"{d3(q.delta.iloc[0])} {ci(q.low.iloc[0], q['high'].iloc[0])} & {int(q.n.iloc[0]):,} & {int(q.projects.iloc[0])}"
                             if len(q) else "-- & -- & --")
            rows.append(f"{NAMES[o] if first else ''} & {k} & " + " & ".join(cells) + " \\\\")
            first = False
    (T / "coldstart_bands.tex").write_text("\n".join(rows) + "\n")
    w = (T / "within.tex").read_text().replace(" (H4)", "")
    (T / "within_rq.tex").write_text(w)


def nofallback():
    """Supplement: the twelve main comparisons on test sprints that need no fallback (jr/timevalid_nofallback.py)."""
    d = {c: pd.read_csv(jr.ROOT / "results" / f / "tv_nofallback.csv") for c, f in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
    m = {c: pd.read_csv(jr.ROOT / "results" / f / "tv_main.csv") for c, f in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
    rows, prev, n = [], None, {}
    for xt, xr in zip(d["T"].itertuples(), d["R"].itertuples()):
        assert (xt.rq, xt.outcome) == (xr.rq, xr.outcome)
        if prev is not None and xt.rq != prev:
            rows.append("\\midrule")
        lab = NAMES[xt.outcome] + ("" if pd.isna(xt.checkpoint) else f", {int(xt.checkpoint * 100)}\\%")
        rows.append(f"{xt.rq if xt.rq != prev else ''} & {lab} & {d3(xt.delta)} {ci(xt.lo, xt.hi)} & {d3(xr.delta)} {ci(xr.lo, xr.hi)} \\\\")
        prev = xt.rq
    (T / "nofallback.tex").write_text("\n".join(rows) + "\n")
    for c in "TR":
        k = ["rq", "outcome", "checkpoint"]
        j = d[c].assign(ck=d[c].checkpoint.fillna(-1)).merge(m[c].assign(ck=m[c].checkpoint.fillna(-1))[["rq", "outcome", "ck", "p_holm"]], on=["rq", "outcome", "ck"])
        surv = j[j.p_holm < 0.05]
        n[f"Nf{c}"] = int(d[c].n.max()); n[f"NfHold{c}"] = int(d[c].lo.map(HOLD).sum())
        n[f"NfSurv{c}"] = len(surv); n[f"NfSurvHold{c}"] = int(surv.lo.map(HOLD).sum())
    with open(T / "answernums.tex", "a") as f:
        f.write("\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in n.items()) + "\n")
    return n


def main():
    by_first("planning_auc_main", "planning_auc_sp")
    by_first("insprint_auc_main", "insprint_auc_sp")
    by_first("fair_main", "fair_sp")
    by_first("transfer_main", "transfer_sp")
    by_first("labels_two", "labels_two_sp")
    by_second("within", "within_sp")
    by_second("timevalid", "timevalid_sp")
    print(answers())
    print(matched())
    print(export_vs_asof())
    bands()
    print(nofallback())


if __name__ == "__main__":
    main()
