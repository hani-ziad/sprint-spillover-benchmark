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


def answers():
    d = pd.read_csv(jr.RESULTS / "hypotheses.csv")
    d["checkpoint"] = pd.to_numeric(d["checkpoint"], errors="coerce")
    n_all = len(d)
    m = d[d.outcome.isin(NAMES)].copy()
    mark = lambda lo: "$\\checkmark$" if lo > 0 else ""
    rows, prev = [], None
    for r in m.itertuples():
        if prev is not None and r.h != prev:
            rows.append("\\midrule")
        lab = NAMES[r.outcome] + ("" if pd.isna(r.checkpoint) else f", {int(r.checkpoint * 100)}\\%")
        p = "$<$0.001" if r.p_holm < 0.001 else f"{r.p_holm:.3f}"
        rp = "$<$0.001" if r.r_p_holm < 0.001 else f"{r.r_p_holm:.3f}"
        rows.append(f"{RQ[r.h] if r.h != prev else ''} & {lab} & {d3(r.delta)} & {ci(r.lo, r.hi)} & {p} & {mark(r.lo)}"
                    f" & {d3(r.r_delta)} & {ci(r.r_lo, r.r_hi)} & {rp} & {mark(r.r_lo)} \\\\")
        prev = r.h
    (T / "answers.tex").write_text("\n".join(rows) + "\n")
    t, r = m.lo > 0, m.r_lo > 0
    nums = {
        "NAll": n_all,                                   # comparisons in the study, late labels included
        "NMain": len(m),                                 # comparisons in the main text
        "NHoldMainT": int(t.sum()),
        "NHoldMainR": int(r.sum()),
        "NHoldMainBoth": int((t & r).sum()),
        "NHoldMainHolmT": int((m.p_holm < 0.05).sum()),
        "NHoldMainHolmR": int((m.r_p_holm < 0.05).sum()),
    }
    words = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight",
             9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}
    body = "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in nums.items())
    body += "\n" + "\n".join(f"\\newcommand{{\\{k}W}}{{{words.get(v, v)}}}" for k, v in nums.items()) + "\n"
    (T / "answernums.tex").write_text(body)
    return nums


def main():
    by_first("planning_auc_main", "planning_auc_sp")
    by_first("insprint_auc_main", "insprint_auc_sp")
    by_first("fair_main", "fair_sp")
    by_first("transfer_main", "transfer_sp")
    by_first("labels_two", "labels_two_sp")
    by_second("within", "within_sp")
    by_second("timevalid", "timevalid_sp")
    print(answers())


if __name__ == "__main__":
    main()
