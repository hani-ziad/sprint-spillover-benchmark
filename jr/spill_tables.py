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
    d = pd.read_csv(jr.RESULTS / "hypotheses.csv")
    d["checkpoint"] = pd.to_numeric(d["checkpoint"], errors="coerce")
    n_all = len(d)
    m = d[d.outcome.isin(NAMES)].copy()
    tvT, tvR = _tv("tawos_all_clean"), _tv("redhat_clean")
    m["tv_lo"] = [tvT(r.h, r.outcome, r.checkpoint) for r in m.itertuples()]
    m["r_tv_lo"] = [tvR(r.h, r.outcome, r.checkpoint) for r in m.itertuples()]
    mark = lambda lo: "$\\checkmark$" if HOLD(lo) else ""
    rows, prev = [], None
    for r in m.itertuples():
        if prev is not None and r.h != prev:
            rows.append("\\midrule")
        lab = NAMES[r.outcome] + ("" if pd.isna(r.checkpoint) else f", {int(r.checkpoint * 100)}\\%")
        p = "$<$0.001" if r.p_holm < 0.001 else f"{r.p_holm:.3f}"
        rp = "$<$0.001" if r.r_p_holm < 0.001 else f"{r.r_p_holm:.3f}"
        rows.append(f"{RQ[r.h] if r.h != prev else ''} & {lab} & {d3(r.delta)} & {ci(r.lo, r.hi)} & {p} & {mark(r.lo)} & {mark(r.tv_lo)}"
                    f" & {d3(r.r_delta)} & {ci(r.r_lo, r.r_hi)} & {rp} & {mark(r.r_lo)} & {mark(r.r_tv_lo)} \\\\")
        prev = r.h
    (T / "answers.tex").write_text("\n".join(rows) + "\n")
    m.to_csv(jr.RESULTS / "answers_main.csv", index=False)
    t, r = m.lo.map(HOLD), m.r_lo.map(HOLD)
    t2, r2 = t & m.tv_lo.map(HOLD), r & m.r_tv_lo.map(HOLD)
    nums = {
        "NAll": n_all,                                   # comparisons in the study, late labels included
        "NMain": len(m),                                 # comparisons in the main text
        "NHoldMainT": int(t.sum()),
        "NHoldMainR": int(r.sum()),
        "NHoldMainBoth": int((t & r).sum()),
        "NHoldMainHolmT": int((m.p_holm < 0.05).sum()),
        "NHoldMainHolmR": int((m.r_p_holm < 0.05).sum()),
        "NHoldTwoT": int(t2.sum()),                      # hold under the per-project split and the time-valid rerun
        "NHoldTwoR": int(r2.sum()),
        "NHoldTwoBoth": int((t2 & r2).sum()),
        "NHolmTwoR": int(((m.r_p_holm < 0.05) & r2).sum()),
    }
    words = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight",
             9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}
    body = "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in nums.items())
    body += "\n" + "\n".join(f"\\newcommand{{\\{k}W}}{{{words.get(v, v)}}}" for k, v in nums.items()) + "\n"
    (T / "answernums.tex").write_text(body)
    hy = (T / "hypotheses.tex").read_text()
    hy = re.sub(r"\bH([1-4])\b", r"RQ\1", hy)
    # an interval that ends at 0.000 does not count as above zero (same rule as the main table)
    hy = re.sub(r"(\[0\.000, [^\]]*\] & [^&]*& )\$\\checkmark\$", r"\1", hy)
    hy = re.sub(r"(\[0\.000, [^\]]*\] & )\$\\checkmark\$", r"\1", hy)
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


if __name__ == "__main__":
    main()
