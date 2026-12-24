"""Main-text tables and numbers under the time-valid protocol (24 Dec 2026, after an outside review asked that the
main tables use the primary protocol and not the per-project split).

Reads results/<cohort>/timevalid_auc.csv, timevalid_rq3_auc.csv, timevalid_diff.csv and timevalid_rq3_diff.csv
(written by jr/timevalid.py; nothing is refitted here) and writes
  paper/tables/tv_planning_auc.tex   planning-time AUC, both cohorts
  paper/tables/tv_insprint_auc.tex   in-sprint AUC, both cohorts
  paper/tables/tv_fair.tex           what each family adds during the sprint, both cohorts
  paper/tables/tvtabnums.tex         the numbers the text quotes from them
    python -m jr.tv_tables
"""
from __future__ import annotations

import pandas as pd

from jr import ROOT

COH = (("T", "tawos_all_clean"), ("R", "redhat_clean"))
OUT = (("spillover", "Spillover", "Sp"), ("serious_spillover", "Serious spillover", "Ss"))
T = ROOT / "paper" / "tables"


def num(x):
    return f"{x:.3f}"


def d(x):
    return "0.000" if abs(x) < 0.0005 else f"{x:+.3f}".replace("-", "$-$")


def ci(lo, hi):
    return f"[{d(lo)}, {d(hi)}]"


def load(name):
    out = {}
    for c, folder in COH:
        x = pd.read_csv(ROOT / "results" / folder / name)
        x = x[x.protocol == "time-valid"].copy()
        x["checkpoint"] = x.checkpoint.fillna(0)
        out[c] = x
    return out


def main():
    auc, auc3 = load("timevalid_auc.csv"), load("timevalid_rq3_auc.csv")
    dif, dif3 = load("timevalid_diff.csv"), load("timevalid_rq3_diff.csv")

    def a(c, o, cp, feat):
        src = auc3 if feat in ("choet", "choet+ctx") else auc
        r = src[c][(src[c].outcome == o) & (src[c].checkpoint == cp) & (src[c].features == feat)]
        assert len(r) == 1, (c, o, cp, feat, len(r))
        return float(r.pooled.iloc[0])

    def df(c, o, cp, comp):
        src = dif3 if "choet" in comp else dif
        r = src[c][(src[c].outcome == o) & (src[c].checkpoint == cp) & (src[c].comparison == comp)]
        assert len(r) == 1, (c, o, cp, comp, len(r))
        return r.iloc[0]

    rows = [f"{lab} & " + " & ".join(num(a(c, o, 0, f)) for c, _ in COH for f in ("scope", "strict", "strict+new")) + r" \\"
            for o, lab, _ in OUT]
    (T / "tv_planning_auc.tex").write_text("\n".join(rows) + "\n")

    sets = ("worki", "choet", "choet+ctx", "ours", "ours+worki")
    rows = []
    for o, lab, _ in OUT:
        for i, cp in enumerate((0.25, 0.5)):
            rows.append(f"{lab if i == 0 else ''} & {int(cp * 100)}\\% & " +
                        " & ".join(num(a(c, o, cp, f)) for c, _ in COH for f in sets) + r" \\")
    (T / "tv_insprint_auc.tex").write_text("\n".join(rows) + "\n")

    comps = ("ours+worki - ours", "choet+ctx - choet", "ours - choet+ctx")
    rows = []
    for o, lab, _ in OUT:
        for i, cp in enumerate((0.25, 0.5)):
            cells = []
            for c, _ in COH:
                for comp in comps:
                    r = df(c, o, cp, comp)
                    cells.append(f"{d(r.pooled_delta)} {ci(r.p_low, r.p_high)}")
            rows.append(f"{lab if i == 0 else ''} & {int(cp * 100)}\\% & " + " & ".join(cells) + r" \\")
    (T / "tv_fair.tex").write_text("\n".join(rows) + "\n")

    m = {}
    for c, _ in COH:
        for o, _, s in OUT:
            r = df(c, o, 0, "strict - scope")
            m[f"Ttd{c}Str{s}"], m[f"Ttc{c}Str{s}"] = d(r.pooled_delta), ci(r.p_low, r.p_high)
            m[f"Tta{c}{s}Scope"], m[f"Tta{c}{s}New"] = num(a(c, o, 0, "scope")), num(a(c, o, 0, "strict+new"))
            for cp, k in ((0.25, "A"), (0.5, "B")):
                m[f"Tta{c}{s}{k}Ours"] = num(a(c, o, cp, "ours"))
                r = df(c, o, cp, "choet+ctx - choet")
                m[f"Ttd{c}Ctx{s}{k}"], m[f"Ttc{c}Ctx{s}{k}"] = d(r.pooled_delta), ci(r.p_low, r.p_high)
                r = df(c, o, cp, "ours - choet+ctx")
                m[f"Ttd{c}Prog{s}{k}"], m[f"Ttc{c}Prog{s}{k}"] = d(r.pooled_delta), ci(r.p_low, r.p_high)
    gaps = [float(df(c, o, cp, "ours - worki").pooled_delta) for c, _ in COH for o, _, _ in OUT for cp in (0.25, 0.5)]
    m["TtOwMin"], m["TtOwMax"] = f"{min(gaps):.2f}", f"{max(gaps):.2f}"
    for c, _ in COH:
        m[f"TtN{c}Plan"] = f"{int(auc[c][(auc[c].stage == 'planning') & (auc[c].outcome == 'spillover')].n.iloc[0]):,}"
    (T / "tvtabnums.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items()))
    print("wrote tv_planning_auc.tex, tv_insprint_auc.tex, tv_fair.tex, tvtabnums.tex", len(m), "macros")
    for k in ("TtdTStrSp", "TtdTStrSs", "TtcTStrSs", "TtdRStrSp", "TtdRStrSs", "TtcRStrSs", "TtOwMin", "TtOwMax",
              "TtdTCtxSsA", "TtcTCtxSsA", "TtdTCtxSsB", "TtdRCtxSsA", "TtdRCtxSsB", "TtdTProgSsA", "TtdTProgSsB", "TtcTProgSsB",
              "TtdRProgSsA", "TtdRProgSsB", "TtcRProgSsB", "TtcRCtxSsA", "TtcRCtxSsB", "TtcTCtxSsB"):
        print(k, m[k])


def thresholds():
    """paper/tables/tv_thresholds.tex and tvthrnums.tex: RQ1 and RQ4 at other thresholds of the carry ratio
    (results/<cohort>/tv_balanced.csv from jr/timevalid_balanced.py; the 30% row is the paper's main analysis, tv_main.csv)."""
    names = (("serious_spillover_20", "At least 20\\%", "Tw"), ("serious_spillover", "At least 30\\% (main)", "Th"),
             ("serious_spillover_50", "At least 50\\%", "Fi"), ("serious_spillover_median", "Above the training median", "Med"))
    data, m = {}, {}
    for c, folder in COH:
        b = pd.read_csv(ROOT / "results" / folder / "tv_balanced.csv")
        g = pd.read_csv(ROOT / "results" / folder / "tv_main.csv")
        g = g[(g.outcome == "serious_spillover") & g.rq.isin(["RQ1", "RQ4"])].copy()
        g["positive_rate"] = float(pd.read_csv(ROOT / "results" / folder / "tv_balanced_base.csv").positive_rate.iloc[0])
        data[c] = pd.concat([b, g[["rq", "outcome", "positive_rate", "delta", "lo", "hi"]]], ignore_index=True).set_index(["outcome", "rq"])
    rows = []
    for o, lab, key in names:
        cells = []
        for c, _ in COH:
            cells.append(f"{100 * data[c].loc[(o, 'RQ1')].positive_rate:.0f}\\%")
            for rq in ("RQ1", "RQ4"):
                r = data[c].loc[(o, rq)]
                cells.append(f"{d(r.delta)} {ci(r.lo, r.hi)}")
                w = {"RQ1": "One", "RQ4": "Four"}[rq]
                m[f"Tb{c}{key}{w}d"], m[f"Tb{c}{key}{w}c"] = d(r.delta), ci(r.lo, r.hi)
            m[f"TbPos{c}{key}"] = f"{100 * data[c].loc[(o, 'RQ1')].positive_rate:.0f}"
        rows.append(f"{lab} & " + " & ".join(cells) + " \\\\")
    (T / "tv_thresholds.tex").write_text("\n".join(rows) + "\n")
    (T / "tvthrnums.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items()))
    print(open(T / "tv_thresholds.tex").read())


def extra():
    """tvextranums.tex: the median-label in-sprint comparisons and RQ1 without the story-point features
    (results/<cohort>/tv_median.csv and tv_noest.csv from jr/timevalid_extra.py)."""
    m = {}
    for c, folder in COH:
        md = pd.read_csv(ROOT / "results" / folder / "tv_median.csv")
        for _, r in md.iterrows():
            k = f"Tm{c}{'Two' if r.rq == 'RQ2' else 'Three'}{'A' if r.checkpoint == 0.25 else 'B'}"
            m[k + "d"], m[k + "c"] = d(r.delta), ci(r.lo, r.hi)
        ne = pd.read_csv(ROOT / "results" / folder / "tv_noest.csv")
        for _, r in ne.iterrows():
            k = f"Tn{c}{'Two' if r.comparison.startswith('strict+2') else 'Est'}{'Ss' if r.outcome == 'serious_spillover' else 'Sp'}"
            m[k + "d"], m[k + "c"] = d(r.delta), ci(r.lo, r.hi)
    (T / "tvextranums.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items()))
    print("wrote tvextranums.tex", len(m), "macros")


if __name__ == "__main__":
    main()
    thresholds()
    extra()
