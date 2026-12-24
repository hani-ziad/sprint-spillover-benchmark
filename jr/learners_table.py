"""Write paper/tables/learners.tex and paper/tables/learnernums.tex: the main comparisons under all three learners.

Section III-C3 defines logistic regression, a random forest and gradient boosting; the paper's tables use gradient
boosting only. This table reports the other two from the TAWOS result files that already hold them (planning time:
results/tawos_all_clean/planning_differences.csv; in-sprint: insprint_differences.csv). Per-project time split,
pooled AUC, 95% project-level interval. The Red Hat replication was run with gradient boosting only.

    python -m jr.learners_table
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "tawos_all_clean"
LEARNERS = [("Logistic regression", "LR"), ("Random forest", "RF"), ("Gradient boosting", "GB")]
OUTS = ["spillover", "serious_spillover", "late_closure"]


def fmt(r):
    s = "0.000" if abs(r.delta) < 0.0005 else f"{r.delta:+.3f}".replace("-", "$-$")
    return s + ("$^{\\ast}$" if (r.ci_low > 0 or r.ci_high < 0) else "")


def main():
    p = pd.read_csv(RES / "planning_differences.csv")
    p = p[p.protocol == "time"]
    i = pd.read_csv(RES / "insprint_differences.csv")
    i = i[(i.protocol == "time") & (i.checkpoint == 0.5)]

    def get(d, model, comp, out):
        return d[(d.model == model) & (d.comparison == comp) & (d.outcome == out)].iloc[0]

    rows, macros = [], {}
    blocks = [("New features (strict+new $-$ strict)", p, "strict+new - strict", OUTS),
              ("History and project (strict $-$ scope)", p, "strict - scope", OUTS),
              ("Counts over burndown at 50\\% (ours $-$ worki)", i, "ours - worki", OUTS[:2]),
              ("Burndown added at 50\\% (ours+worki $-$ ours)", i, "ours+worki - ours", OUTS[:2])]
    for title, d, comp, outs in blocks:
        rows.append(f"\\multicolumn{{4}}{{@{{}}l}}{{\\emph{{{title}}}}} \\\\")
        for model, short in LEARNERS:
            cells = [fmt(get(d, model, comp, o)) if o in outs else "---" for o in OUTS]
            rows.append(f"\\quad {model} & " + " & ".join(cells) + r" \\")
    (ROOT / "paper" / "tables" / "learners.tex").write_text("\n".join(rows) + "\n")

    # text macros: new-feature gains for serious spillover, and the burndown range, per learner
    for model, short in LEARNERS:
        r = get(p, model, "strict+new - strict", "serious_spillover")
        macros[f"Ln{short}Ss"] = f"{r.delta:+.3f}".replace("-", "$-$")
        macros[f"Ln{short}SsCI"] = f"[{r.ci_low:+.3f}, {r.ci_high:+.3f}]".replace("-", "$-$")
        r = get(p, model, "strict+new - strict", "spillover")
        macros[f"Ln{short}Sp"] = f"{r.delta:+.3f}".replace("-", "$-$")
    add = i[(i.comparison == "ours+worki - ours") & i.outcome.isin(OUTS[:2])]
    macros["LnAddMax"] = f"{add.delta.abs().max():.3f}"
    (ROOT / "paper" / "tables" / "learnernums.tex").write_text(
        "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()))
    print("wrote paper/tables/learners.tex and learnernums.tex")


def tv():
    """paper/tables/tvlearners.tex and tvlearnernums.tex: the twelve main comparisons under the time-valid protocol with
    all three learners, in both cohorts (results/<cohort>/tv_learners.csv from jr/timevalid_learners.py, and tv_main.csv)."""
    keys = ["rq", "outcome", "checkpoint"]
    out, surv = {}, {}
    for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean")):
        g = pd.read_csv(ROOT / "results" / d / "tv_main.csv"); g["model"] = "Gradient boosting"
        l = pd.read_csv(ROOT / "results" / d / "tv_learners.csv")
        a = pd.concat([l, g[l.columns.intersection(g.columns)]], ignore_index=True)
        a["checkpoint"] = a.checkpoint.fillna(0)
        out[c] = a.set_index(["model"] + keys)
    g = out["T"].loc["Gradient boosting"].index
    order = sorted(g, key=lambda k: (k[0], k[1] != "spillover", k[2]))
    name = {"spillover": "Spillover", "serious_spillover": "Serious spillover"}
    rows = []
    for k in order:
        cells = []
        for c in "TR":
            for model, short in LEARNERS:
                r = out[c].loc[(model,) + k]
                s = "0.000" if abs(r.delta) < 0.0005 else f"{r.delta:+.3f}".replace("-", "$-$")
                s += "$^{\\ast}$" if round(r.lo, 3) > 0 else ""
                s += "$^{\\dagger}$" if r.p_holm < 0.05 else ""
                cells.append(s)
                surv[(c, short, k)] = bool(r.p_holm < 0.05)
        at = "" if k[2] == 0 else f", {int(k[2] * 100)}\\%"
        rows.append(f"{k[0]} & {name[k[1]]}{at} & " + " & ".join(cells) + " \\\\")
    (ROOT / "paper" / "tables" / "tvlearners.tex").write_text("\n".join(rows) + "\n")
    m = {}
    for c in "TR":
        for _, short in LEARNERS:
            m[f"Tl{short}Surv{c}"] = sum(surv[(c, short, k)] for k in order)
    both_gb = [k for k in order if surv[("T", "GB", k)] and surv[("R", "GB", k)]]
    for _, short in LEARNERS:
        m[f"Tl{short}Both"] = sum(surv[("T", short, k)] and surv[("R", short, k)] for k in order)
        m[f"Tl{short}OfGB"] = sum(surv[("T", short, k)] and surv[("R", short, k)] for k in both_gb)
    (ROOT / "paper" / "tables" / "tvlearnernums.tex").write_text(
        "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items()))
    print("wrote paper/tables/tvlearners.tex and tvlearnernums.tex", m)
    for k in both_gb:
        print(k, {short: (surv[("T", short, k)], surv[("R", short, k)]) for _, short in LEARNERS})


if __name__ == "__main__":
    main()
    tv()
