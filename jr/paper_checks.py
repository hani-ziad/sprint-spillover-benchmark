"""Check the verbal claims of paper/main_body.tex against the result files.

    python -m jr.paper_checks        (JR_TAWOS_DIR=data/raw/tawos_all JR_EXCLUDE_UNRECORDED=1)

Plain numbers in the paper are macros written by jr/macros.py and jr/tables.py, so they cannot drift.
What remains are statements such as "holds", "about zero", "none of these intervals clears zero" or
"0.13 to 0.19". Each check names the text as it appears in the paper; a check also fails if that text
is no longer in the paper, so the checks cannot silently go stale.
"""
from __future__ import annotations

import re

import pandas as pd

import jr
from jr.data import recording_check
from jr.robust import nothing_finished_projects

TEXT = re.sub(r"\s+", " ", (jr.ROOT / "paper" / "main_body.tex").read_text() + "\n" + (jr.ROOT / "paper" / "supplement_body.tex").read_text())  # paper and supplementary material
R = jr.RESULTS
GB = "Gradient boosting"
pall = pd.read_csv(R / "planning_differences.csv")
pdf = pall[pall.model == GB]
idf = pd.read_csv(R / "insprint_differences.csv"); idf = idf[idf.model == GB]
cf = pd.read_csv(R / "confirm_differences.csv")
hyp = pd.read_csv(R / "hypotheses.csv")
fails, n = [], 0


def check(text, ok):
    global n
    n += 1
    found = text in TEXT
    good = bool(ok) and found
    print(("PASS " if good else "FAIL ") + text + ("" if found else "  [text not in paper]"))
    if not good:
        fails.append(text)


def P(o, comp, prot="time", col="delta", model=GB):
    q = pall[(pall.outcome == o) & (pall.comparison == comp) & (pall.protocol == prot) & (pall.model == model)]
    return float(q[col].iloc[0])


def I(o, comp, cp, prot="time", col="delta"):
    return float(idf[(idf.outcome == o) & (idf.comparison == comp) & (idf.checkpoint == cp) & (idf.protocol == prot)][col].iloc[0])


def C(stage, o, comp, cp=None, col="delta"):
    q = cf[(cf.stage == stage) & (cf.outcome == o) & (cf.comparison == comp)]
    if cp is not None:
        q = q[q.checkpoint == cp]
    return float(q[col].iloc[0])


SPILL = ("spillover", "serious_spillover")
LATE = ("late_closure", "seriously_late")
ALL4 = SPILL + LATE
CPS = (0.25, 0.5)

# measurability check
rc = pd.read_csv(jr.DATA / "recording_check.csv")
check("Three projects stand out", rc.excluded.sum() == 3)
check("so any cut-off between 1\\% and 56\\% picks the same three projects",
      rc[~rc.excluded].share.max() < 0.01 and rc[rc.excluded].share.min() >= 0.56)
if (jr.EXTERNAL_RAW / "mariadb").exists():  # the outside data is not redistributed (data/raw/NOTICE.md)
    ext = pd.concat([recording_check(jr.EXTERNAL_RAW / inst) for inst in ("mariadb", "mongodb")])
    check("All ten pass the measurability check", (~ext.excluded).all() and len(ext) == 10)
else:
    print("SKIP All ten pass the measurability check  [outside data not present]")
f = pd.read_csv(jr.DATA / "planning_frame.csv")
nf = nothing_finished_projects(f)
check("Two other projects, Appcelerator Daemon and Hyperledger Indy Node, also show sprints that finish nothing",
      nf == ["Appcelerator Daemon", "Hyperledger Indy Node"])
check("but their unfinished issues are genuinely open in the export", rc.set_index("project").loc[nf, "share"].max() < 0.01)

# hypotheses
h2 = [I(o, "ours - worki", cp) for o in SPILL for cp in CPS]
h3 = [I(o, "ours - choet", cp) for o in ALL4 for cp in CPS]
los = {(o, cp): I(o, "ours - choet", cp, col="ci_low") for o in ALL4 for cp in CPS}
fine = pd.read_csv(R / "hypotheses_fine.csv")
fl = lambda o, cp: float(fine[(fine.h == "H3") & (fine.outcome == o) & (fine.checkpoint == cp)].lo.iloc[0])

h4 = hyp[(hyp.h == "H4") & (hyp.outcome == "serious_spillover")].iloc[0]
rdv = pd.read_csv(R / "robust_differences.csv")
rrs = pd.read_csv(R / "robust_restricted.csv")
rhs = pd.read_csv(R / "robust_history.csv")
unc = pd.read_csv(jr.ROOT / "results" / "tawos_all" / "planning_differences.csv")
pick = lambda d: d[(d.outcome == "serious_spillover") & (d.comparison == "strict+new - scope")]
variants_lo = ([float(x) for x in pick(rdv).ci_low] + [float(x) for x in pick(rrs[rrs.model == GB] if "model" in rrs else rrs).ci_low]
               + [float(x) for x in pick(rhs[rhs.stage == "planning"]).ci_low]
               + [float(pick(unc[(unc.model == GB) & (unc.protocol == "time")]).ci_low.iloc[0])])

# within-project analysis (jr/within.py)
wd = pd.read_csv(R / "within_differences.csv")
W = lambda st, o, comp, cp=None, col="delta": float(wd[(wd.stage == st) & (wd.outcome == o) & (wd.comparison == comp)
                                                       & ((wd.checkpoint == cp) if cp is not None else wd.checkpoint.isna())][col].iloc[0])
wk_ok = all(W("in-sprint", o, "ours - worki", cp, "ci_low") > 0 for o in SPILL for cp in CPS)
add_w = max(W("in-sprint", o, "ours+worki - ours", cp) for o in ALL4 for cp in CPS)

# Red Hat replication (jr/replicate.py)
RHR = jr.ROOT / "results" / "redhat_clean"
xd = pd.read_csv(RHR / "replicate_differences.csv")
X = lambda st, o, comp, cp=None, col="delta": float(xd[(xd.stage == st) & (xd.outcome == o) & (xd.comparison == comp)
                                                       & ((xd.checkpoint == cp) if cp is not None else xd.checkpoint.isna())][col].iloc[0])
yd = pd.read_csv(RHR / "within_differences.csv")
Y = lambda st, o, comp, cp=None, col="delta": float(yd[(yd.stage == st) & (yd.outcome == o) & (yd.comparison == comp)
                                                       & ((yd.checkpoint == cp) if cp is not None else yd.checkpoint.isna())][col].iloc[0])
zd = pd.read_csv(RHR / "transfer_differences.csv").set_index(["outcome", "comparison"])
Z = lambda o, comp, col="delta": float(zd.loc[(o, comp), col])
h2all = [I(o, "ours - worki", cp) for o in SPILL for cp in CPS] + [X("in-sprint", o, "ours - worki", cp) for o in SPILL for cp in CPS]
check('and the indicators add no clear gain to them',
      all(W("in-sprint", o, "ours - worki", cp, "ci_low") > 0 and Y("in-sprint", o, "ours - worki", cp, "ci_low") > 0 for o in SPILL for cp in CPS)
      and max(max(W("in-sprint", o, "ours+worki - ours", cp), Y("in-sprint", o, "ours+worki - ours", cp)) for o in ALL4 for cp in CPS) < 0.01)
check('burndown-shape indicators add no clear gain to simple progress counts',
      all(W("in-sprint", o, "ours - worki", cp, "ci_low") > 0 and Y("in-sprint", o, "ours - worki", cp, "ci_low") > 0 for o in SPILL for cp in CPS)
      and max(max(W("in-sprint", o, "ours+worki - ours", cp), Y("in-sprint", o, "ours+worki - ours", cp)) for o in ALL4 for cp in CPS) < 0.01)
# model ageing (jr/decay.py)
gR = pd.read_csv(RHR / "decay_differences.csv"); gT = pd.read_csv(jr.RESULTS / "decay_differences.csv")
gaR = pd.read_csv(RHR / "decay_auc.csv"); gaT = pd.read_csv(jr.RESULTS / "decay_auc.csv")
G = lambda df, o, k, feat="strict+new", col="delta": float(df[(df.outcome == o) & (df.features == feat) & (df.age == k)][col].iloc[0])
AGED3 = ("spillover", "serious_spillover", "late_closure")
check("On Red Hat a three-year-old model ranks every outcome worse", all(G(gR, o, 3, col="ci_high") < 0 for o in AGED3))
check("On TAWOS the estimates point the same way but no interval excludes zero",
      all(G(gT, o, 3) < 0 for o in ("serious_spillover", "late_closure"))
      and all(G(gT, o, k, col="ci_low") < 0 < G(gT, o, k, col="ci_high") for o in ("serious_spillover", "late_closure") for k in (1, 2, 3)))
check("plain spillover cannot be scored there",
      int(gaT[(gaT.outcome == "spillover") & (gaT.features == "strict+new") & (gaT.age == 0)].project_years.iloc[0]) < 5)
check("as few as", int(gaR[(gaR.features == "strict+new") & (gaR.age == 3)].n_train_min.min()) == 209
      and int(gaR[(gaR.features == "strict+new") & (gaR.age == 0)].n_train_min.min()) == 905)
MS = "strict+new (size-matched)"
check('the three-year-old one still loses', G(gR, "spillover", 3, MS, "ci_high") < 0 and G(gR, "late_closure", 3, MS, "ci_high") < 0)
check("while for serious spillover the loss is no longer clear", G(gR, "serious_spillover", 3, MS, "ci_high") > 0)
check("The gain of the new features survives ageing", G(gR, "serious_spillover", 3, "new gain", "ci_low") > 0)
check("the features that carry across are the new ones",
      Z("serious_spillover", "strict+new - strict", "ci_low") > 0 and Z("serious_spillover", "strict - scope", "ci_low") < 0)
# second feature round (jr/round2.py)
qT = pd.read_csv(jr.RESULTS / "round2_diff.csv").set_index(["outcome", "set"]); qR = pd.read_csv(RHR / "round2_diff.csv").set_index(["outcome", "set"])
def passes(q, o, st): return q.loc[(o, st), "p_lo"] > 0 and q.loc[(o, st), "w_lo"] > 0
R2 = [(o, st) for o in ("spillover", "serious_spillover", "late_closure") for st in ("+calendar", "+depth", "+issue model", "+all")]
check("No idea met the rule", not any(passes(qT, o, st) and passes(qR, o, st) for o, st in R2))
check("raise late closure on TAWOS when pooled", qT.loc[("late_closure", "+calendar"), "p_lo"] > 0)
check("but not within projects", qT.loc[("late_closure", "+calendar"), "w_lo"] < 0)
check("and not on Red Hat", qR.loc[("late_closure", "+calendar"), "p_lo"] < 0)
check("help serious spillover on Red Hat", passes(qR, "serious_spillover", "+depth"))
check("but not on TAWOS", qT.loc[("serious_spillover", "+depth"), "p_lo"] < 0)
check("clear in neither", qT.loc[("serious_spillover", "+issue model"), "p_lo"] < 0 and qR.loc[("serious_spillover", "+issue model"), "p_lo"] < 0)
rkT = pd.read_csv(jr.RESULTS / "round2_issue_rank.csv").set_index("ranker").auc; rkR = pd.read_csv(RHR / "round2_issue_rank.csv").set_index("ranker").auc
check("little better than issue age alone", 0 < rkT["model"] - rkT["age"] < 0.05 and 0 < rkR["model"] - rkR["age"] < 0.05)
check("None of the three changes plain spillover",
      all(q.loc[("spillover", st), "p_lo"] <= 0 <= q.loc[("spillover", st), "p_hi"] for q in (qT, qR) for st in ("+calendar", "+depth", "+issue model")))
check('None met its rule', not any(passes(qT, o, st) and passes(qR, o, st) for o, st in R2))
check(r"within projects, history alone adds \dPWStrSs{} \cPWStrSs{} for serious spillover on TAWOS and \dPYStrSs{} \cPYStrSs{} on Red Hat",
      W("planning", "serious_spillover", "strict - scope", col="ci_low") < 0 and Y("planning", "serious_spillover", "strict - scope", col="ci_low") < 0
      and W("planning", "spillover", "strict - scope", col="ci_low") < 0 and Y("planning", "spillover", "strict - scope", col="ci_low") < 0)
check('no feature family ranked it much better than committed scope',
      max(P("late_closure", "strict+new - scope"), X("planning", "late_closure", "strict+new - scope")) < 0.05)
h3all = [I(o, "ours - choet", cp) for o in ALL4 for cp in CPS] + [X("in-sprint", o, "ours - choet", cp) for o in ALL4 for cp in CPS]
check('on TAWOS it is team history',
      P("serious_spillover", "strict - scope") > P("serious_spillover", "strict+new - strict")
      and X("planning", "serious_spillover", "strict+new - strict") > X("planning", "serious_spillover", "strict - scope"))
check("helps serious spillover at 25\\%", X("in-sprint", "serious_spillover", "choet+ctx - choet", 0.25, "ci_low") > 0
      and X("in-sprint", "late_closure", "choet+ctx - choet", 0.25, "ci_low") > 0)
check("on Red Hat (", X("in-sprint", "serious_spillover", "ours - choet+ctx", 0.5, "ci_low") > 0)
check("Our full set beats burndown shape alone by",
      all(W("in-sprint", o, "ours - worki", cp, "ci_low") > 0 and Y("in-sprint", o, "ours - worki", cp, "ci_low") > 0 for o in SPILL for cp in CPS))
check("The new features keep one gain in each source",
      W("planning", "spillover", "strict+new - strict", col="ci_low") > 0 and Y("planning", "serious_spillover", "strict+new - strict", col="ci_low") > 0)
check('Team history keeps none: within projects',
      W("planning", "serious_spillover", "strict - scope", col="ci_low") < 0 and Y("planning", "serious_spillover", "strict - scope", col="ci_low") < 0)
check("team history ranks a team's own sprints worse than scope", W("planning", "late_closure", "strict - scope", col="ci_high") < 0)
check('on Red Hat it helps when pooled',
      X("planning", "late_closure", "strict - scope", col="ci_low") > 0 and Y("planning", "late_closure", "strict - scope", col="ci_low") < 0)
check('The models transfer', Z("serious_spillover", "strict+new - scope", "ci_low") > 0)
check("The gain comes from the new features", Z("serious_spillover", "strict+new - strict", "ci_low") > 0 and Z("serious_spillover", "strict - scope", "ci_low") < 0)
check("The new features also help spillover", Z("spillover", "strict+new - strict", "ci_low") > 0 and Z("seriously_late", "strict+new - strict", "ci_low") > 0)
check("As a group they help serious spillover on Red Hat, inside single projects too, and in a model trained on TAWOS and used on Red Hat",
      P("spillover", "strict+new - strict", col="ci_low") > 0 and X("planning", "spillover", "strict+new - strict", col="ci_low") > 0
      and W("planning", "spillover", "strict+new - strict", col="ci_low") > 0 and Y("planning", "serious_spillover", "strict+new - strict", col="ci_low") > 0
      and Z("serious_spillover", "strict+new - strict", "ci_low") > 0)
check("For a single team we found no clear gain from its own history beyond the size of the sprint",
      all(W("planning", o, "strict - scope", col="ci_low") < 0 and Y("planning", o, "strict - scope", col="ci_low") < 0
          for o in ("spillover", "serious_spillover", "late_closure")))
rh_rc = pd.read_csv(jr.ROOT / "data" / "redhat_clean" / "recording_check.csv")
check("all \\RHProj{} projects pass the measurability check", (~rh_rc.excluded).all() and len(rh_rc) == 17)

check("and burndown shape still gives no clear gain", add_w < 0.01)
check("within projects too", W("planning", "spillover", "strict+new - strict", col="ci_low") > 0)

# planning time
check("Plain spillover is mostly a matter of how many issues were committed",
      P("serious_spillover", "strict - scope") > P("spillover", "strict - scope")
      and P("serious_spillover", "strict - scope", "lopo") > P("spillover", "strict - scope", "lopo"))
a = pd.read_csv(R / "planning_auc.csv"); a = a[(a.model == GB) & (a.protocol == "time")]
t = a[a.outcome.isin(SPILL)].set_index(["outcome", "features"])
check("is several times the base rate but well below one",
      all(2 * (1 - t.loc[(o, fs), "positives"] / t.loc[(o, fs), "n"]) < t.loc[(o, fs), "ap_negative"] < 0.6
          for o in SPILL for fs in ("scope", "strict", "strict+new")))

# in-sprint fair comparisons
add = idf[(idf.protocol == "time") & (idf.comparison == "ours+worki - ours")].delta.abs().max()
check("changes AUC by at most", add <= 0.0125)
check("On its own the worki set ranks plain spillover at 50\\% worse than committed scope", I("spillover", "worki - scope", 0.5, col="ci_high") < 0)
check("the worki set ranks worse than scope at 25\\%", I("late_closure", "worki - scope", 0.25, col="ci_high") < 0)
check("none of these intervals clears zero", all(I(o, "choet+ctx - choet", cp, col="ci_low") < 0 for o in SPILL for cp in CPS))
check("Under leave-one-project-out testing it helps serious spillover", I("serious_spillover", "choet+ctx - choet", 0.25, "lopo", "ci_low") > 0)
check("Our progress counts add a little beyond theirs for serious spillover", I("serious_spillover", "ours - choet+ctx", 0.5, col="ci_low") > 0)

# binomial
bd = pd.read_csv(R / "binomial_differences.csv")
gb_bin = lambda d, o: d[(d.outcome == o) & (d.comparison == "strict+new - binomial")]
check("The two cannot be told apart", all(gb_bin(bd, o).ci_low.iloc[0] < 0 for o in SPILL))
bc = pd.read_csv(R / "binomial_confirm.csv")
bv = pd.read_csv(R / "binomial_variance.csv")
check("In every band of sprint size the observed variance of the carry ratio exceeds the binomial variance",
      (bv.var_observed > bv.var_binomial).all())
check("A gap that grows with sprint size", (bv.var_observed / bv.var_binomial).is_monotonic_increasing)
bcal = pd.read_csv(R / "binomial_calibration.csv").set_index(["outcome", "model"])
check("Neither is as well calibrated as gradient boosting",
      all(abs(1 - bcal.loc[(o, "strict+new"), "slope"]) < min(abs(1 - bcal.loc[(o, m), "slope"]) for m in ("binomial", "beta-binomial"))
          for o in SPILL))

# outside
e = pd.read_csv(R / "external_summary.csv"); e = e[e.model == GB].set_index(["outcome", "features"])["mean"]
check("and the history-aware sets score lower", all(e[(o, fs)] < e[(o, "scope")] for o in SPILL for fs in ("strict", "strict+new")))
lc = [e[("late_closure", fs)] for fs in ("scope", "strict", "strict+new")]
check("For late closure all three sets sit between", min(lc) == e[("late_closure", "strict")] and max(lc) == e[("late_closure", "scope")])

# robustness narrative
od = pd.read_csv(jr.ROOT / "results" / "tawos_all" / "planning_differences.csv")
od = od[(od.model == GB) & (od.protocol == "time") & (od.comparison == "strict+new - strict")].set_index("outcome")
check("the new features added more for serious spillover and less for spillover",
      od.loc["serious_spillover", "delta"] > P("serious_spillover", "strict+new - strict")
      and od.loc["spillover", "delta"] < P("spillover", "strict+new - strict"))
cal = pd.read_csv(R / "calibration.csv")
check("which are overconfident", (cal[cal.outcome.isin(LATE) & cal.features.isin(["strict+new", "ours"])].slope < 1).all())

# reconstruction check
recf = R / "reconstruction_check.csv"
if recf.exists():
    rcc = pd.read_csv(recf).iloc[0]
hf = R / "robust_history.csv"
if hf.exists():
    hh = pd.read_csv(hf)
    hc = hh[(hh.comparison == "choet+ctx - choet") & (hh.outcome == "spillover") & (hh.checkpoint == 0.25)].iloc[0]
    check("planning context added to the choet counts gains more than on the full cohort",
          hc.delta > I("spillover", "choet+ctx - choet", 0.25) and hc.ci_low > 0)

# decisions
if (R / "robust_net_benefit.csv").exists():
    nb = pd.read_csv(R / "robust_net_benefit.csv").set_index(["outcome", "p_star"])
    r5, r9 = nb.loc[("serious_spillover", 0.5)], nb.loc[("serious_spillover", 0.9)]
    check("warning on every sprint is almost as good as any model unless warnings are costly",
          max(r5.nb_planning, r5.nb_25, r5.nb_50) - r5.nb_warn_all < 0.03)
    check("the gap is largest", min(r9.nb_planning, r9.nb_50) > r9.nb_warn_all + 0.01)
    lcn = nb.loc["late_closure"]
    prev = float(nb.loc[("late_closure", 0.3), "prevalence"])
    check("warning on all sprints loses at any threshold above the base rate",
          (lcn[lcn.index > prev].nb_warn_all < 0).all() and (lcn[lcn.index < prev].nb_warn_all > 0).all())
    check("the planning-time model gains a little", (lcn.loc[[0.3, 0.5], "nb_planning"] > 0).all())
    check('and waiting never pays',
          all(lcn.loc[p_, "nb_25"] <= lcn.loc[p_, "nb_planning"] + 0.002 and lcn.loc[p_, "nb_50"] <= lcn.loc[p_, "nb_planning"] + 0.002
              for p_ in lcn.index))
    ra = pd.read_csv(R / "robust_auc.csv")
    cuts = pd.to_datetime(ra[ra.protocol == "calendar cut"].best)
    check("in early 2018", (cuts.dt.year == 2018).all() and (cuts.dt.month <= 3).all())
    b = pd.read_csv(R / "robust_budgets.csv")
    pr = lambda o, fs: b[(b.outcome == o) & (b.budget == 0.1) & (b.features == fs)].precision.iloc[0]
    check("the history-aware model raises the hit rate among the top 10\\%",
          pr("serious_spillover_median", "strict+new") > pr("serious_spillover_median", "scope"))

# third round (typed numbers, scratch results in results/round3)
r4 = pd.read_csv(jr.ROOT / "results" / "round3" / "r4_all_diff.csv")
r3 = pd.read_csv(jr.ROOT / "results" / "round3" / "r3_rh_diff.csv")
r5 = pd.read_csv(jr.ROOT / "results" / "round3" / "r5_sonar.csv")
check("Together that makes 69 idea--label--source comparisons", len(r4) == 69)
check("Only two had a pooled interval above zero, none had one within projects, and none passed in both sources",
      (r4.p_lo > 0).sum() == 2 and (r4.w_lo > 0).sum() == 0 and not r4.both.any())
check("every interval included zero", (r3.w_lo <= 0).all() and (r3.p_lo <= 0).all() and r3[["within_d"]].abs().max().iloc[0] <= 0.01)
cm = r4[r4.idea.str.contains("compact")]
check("The compact set stayed within 0.025 AUC of the full set in every comparison", cm[["pooled_d", "within_d"]].abs().max().max() <= 0.025)
sn = r5[r5.comparison == "strict+new - strict"].set_index("outcome").pooled_d
check("(pooled AUC) $+0.016$, $+0.046$ and $+0.006$ for spillover, serious spillover and late closure, all intervals including zero",
      abs(sn["spillover"] - 0.016) < 0.001 and abs(sn["serious_spillover"] - 0.046) < 0.001 and abs(sn["late_closure"] - 0.006) < 0.001
      and (r5[r5.comparison == "strict+new - strict"].p_lo <= 0).all())

# time-valid rerun (jr/timevalid.py); the numbers in the text are macros from the same files
tv = {s: pd.read_csv(jr.ROOT / "results" / d / "timevalid_diff.csv") for s, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
def TV(src, prot, stage, o, comp, col, cp=None):
    q = tv[src][(tv[src].protocol == prot) & (tv[src].stage == stage) & (tv[src].outcome == o) & (tv[src].comparison == comp)]
    return float((q[q.checkpoint == cp] if cp is not None else q)[col].iloc[0])
def early(d):
    f = pd.read_csv(jr.ROOT / "data" / d / "planning_frame.csv", parse_dates=["start_date"])
    f = f[f.split_nonempty.notna()]
    tr, te = f[f.split_nonempty == "train"], f[f.split_nonempty == "test"]
    return int((te.start_date < tr.start_date.max()).sum()), len(te)
check("638 of the 734 nonempty TAWOS test sprints do, and 1,021 of the 1,536 on Red Hat",
      early("tawos_all_clean") == (638, 734) and early("redhat_clean") == (1021, 1536))
NS = "strict+new - strict"
check("with every pooled interval above zero, and adding burndown shape changes AUC by at most",
      all(TV(s, "time-valid", "insprint", o, "ours - worki", "p_low", cp) > 0 for s in "TR" for o in SPILL for cp in CPS))
check("Most findings keep their size",
      TV("T", "time-valid", "planning", "spillover", NS, "p_low") > 0 and TV("T", "time-valid", "planning", "spillover", NS, "w_low") > 0
      and TV("R", "time-valid", "planning", "serious_spillover", NS, "p_low") > 0 and TV("R", "time-valid", "planning", "serious_spillover", NS, "w_low") > 0)
check("History alone still shows no clear within-project gain for serious spillover",
      all(TV(s, "time-valid", "planning", "serious_spillover", "strict - scope", "w_low") < 0 for s in "TR"))
check("Three Red Hat results do not survive, all for plain spillover", TV("R", "paper", "planning", "spillover", NS, "p_low") > 0 and TV("R", "time-valid", "planning", "spillover", NS, "p_low") <= 0)
tvt = pd.read_csv(jr.ROOT / "results" / "redhat_clean" / "timevalid_transfer.csv").set_index(["outcome", "comparison"])
check("still ranks serious spillover better inside Red Hat projects", tvt.loc[("serious_spillover", NS), "ci_low"] > 0)
wkd = {s: pd.read_csv(jr.ROOT / "results" / d / "timevalid_weekday.csv").iloc[0] for s, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
check(r"trained on TAWOS ranks serious spillover better within Red Hat projects, on sprints after the TAWOS data end (mean gain \TvdZNewSs{}, \TvZProj{} projects)",
      tvt.loc[("serious_spillover", NS), "ci_low"] > 0 and tvt.loc[("serious_spillover", "strict - scope"), "ci_low"] <= 0
      and int(tvt.loc[("serious_spillover", NS), "projects"]) == 14)
check('within projects the two gains are for different labels',
      Y("planning", "spillover", NS, col="ci_low") <= 0 and W("planning", "serious_spillover", NS, col="ci_low") <= 0)

# balanced label and single features (added 29 Nov 2026, after the third-party review)
check(r"the new features add \dPTNewSm{} \cPTNewSm",
      P("serious_spillover_median", "strict+new - strict", col="ci_low") > 0)
pf = pd.read_csv(jr.ROOT / "results" / "perfeature" / "perfeature.csv")
def PF(src, out, comp, feat):
    return pf[(pf.source == src) & (pf.outcome == out) & (pf.comparison == comp) & (pf.feature == feat)].iloc[0]
ADD, DROP = "strict + this one - strict", "all four - all but this one"
F4 = ["carried_in_share", "log_median_issue_age", "unestimated_share", "reestimated_share"]
check('Only the median issue age has a clear gain of its own for spillover on TAWOS, and none is needed once the other three are present',
      [f for f in F4 if PF("TAWOS", "spillover", ADD, f).lo > 0] == ["log_median_issue_age"]
      and all(PF("TAWOS", "spillover", DROP, f).lo <= 0 for f in F4))
check("For serious spillover on Red Hat the carried-in share, the issue age and the unestimated share each add on their own, and only the carried-in share is still needed given the others",
      [f for f in F4 if PF("Red Hat", "serious_spillover", ADD, f).lo > 0] == F4[:3]
      and [f for f in F4 if PF("Red Hat", "serious_spillover", DROP, f).lo > 0] == ["carried_in_share"])
check("The re-estimated share shows no clear gain on its own in either source",
      all(PF(s, o, ADD, "reestimated_share").lo <= 0 for s, o in (("TAWOS", "spillover"), ("TAWOS", "serious_spillover"), ("Red Hat", "spillover"), ("Red Hat", "serious_spillover"))))

# abstract headline under the time-valid protocol (29 Nov 2026)
check(r"improve planning-time ranking of serious spillover on Red Hat by \TvvdRNewSs{} AUC, within projects too; their \TvvdTNewSp{} gain for plain spillover on TAWOS was not confirmed there",
      TV("T", "time-valid", "planning", "spillover", NS, "p_low") > 0 and TV("T", "time-valid", "planning", "spillover", NS, "w_low") > 0
      and TV("R", "time-valid", "planning", "serious_spillover", NS, "p_low") > 0 and TV("R", "time-valid", "planning", "serious_spillover", NS, "w_low") > 0
      and TV("T", "time-valid", "planning", "serious_spillover", NS, "w_low") <= 0 and TV("R", "time-valid", "planning", "spillover", NS, "w_low") <= 0
      and TV("R", "time-valid", "planning", "spillover", NS, "p_low") <= 0)
# reopened-issue audit (results/redhat_clean/reopen_audit)
import json as _json
ro = _json.loads((jr.ROOT / "results" / "redhat_clean" / "reopen_audit" / "summary.json").read_text())
check("None had been resolved at the sprint start", ro["resolved_at_start_but_counted_committed"] == 0)
# full TAWOS replay (results/tawos_all_clean/reopen_audit.json, reopen_relabel.csv)
tr = _json.loads((jr.ROOT / "results" / "tawos_all_clean" / "reopen_audit.json").read_text())
rl = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "reopen_relabel.csv").set_index(["outcome", "labels"])
check(r"replayed them for all \TRoPairs{} committed issue--sprint pairs", tr["pairs"] == 27765 and tr["sprints"] == 2409)
check("always the same way: the issue had been resolved by then, but its final resolution date is later",
      tr["end_unfinished_by_history_but_done_by_rule"] == 0 and tr["mismatch_at_planned_end"] == tr["end_mismatch_on_reopened_issues"] + tr["end_mismatch_resolution_reset_without_reopening"])
bp = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "reopen_by_project.csv")
check(r"from none in \TRoProjNone{} projects to \TRoProjMax\% in \TRoProjMaxName{}",
      bp.end_mismatch.sum() == tr["mismatch_at_planned_end"] and bp.pairs.sum() == tr["pairs"])
check("all towards fewer spillovers", tr["spillover_rate_history"] < tr["spillover_rate_rule"] and tr["serious_spillover_rate_history"] < tr["serious_spillover_rate_rule"])
check(r"the spillover gain of the new features on TAWOS stays clear on the replayed labels (\TRoDSp{}, against \TRoDSpPaper{} with the paper's labels)",
      rl.loc[("spillover", "replayed"), "lo"] > 0 and abs(rl.loc[("spillover", "paper"), "delta"] - 0.0373) < 5e-4)
check(r"and their serious-spillover gain becomes clear (\TRoDSs{}, against \TRoDSsPaper{})",
      rl.loc[("serious_spillover", "paper"), "lo"] <= 0 and rl.loc[("serious_spillover", "replayed"), "lo"] > 0)
tvr = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "reopen_relabel_tv.csv").set_index(["labels", "test", "outcome"])
check(r"The time-valid rerun gives the same picture: spillover \TRoTvSp{} pooled and \TRoTvwSp{} within projects",
      tvr.loc[("replayed", "time-valid TAWOS", "spillover"), "lo"] > 0 and tvr.loc[("replayed", "time-valid TAWOS", "spillover"), "w_lo"] > 0
      and tvr.loc[("replayed", "time-valid TAWOS", "serious_spillover"), "lo"] > 0 and tvr.loc[("replayed", "time-valid TAWOS", "serious_spillover"), "w_lo"] > 0
      # the paper-label run must reproduce the published time-valid numbers
      and abs(tvr.loc[("paper", "time-valid TAWOS", "spillover"), "delta"] - TV("T", "time-valid", "planning", "spillover", NS, "pooled_delta")) < 1e-9)
check(r"still ranks serious spillover better within Red Hat projects (mean gain \TRoTrSs{} over \TRoTrProj{} projects, against \TvdZNewSs{})",
      tvr.loc[("replayed", "time-valid transfer", "serious_spillover"), "w_lo"] > 0
      and abs(tvr.loc[("paper", "time-valid transfer", "serious_spillover"), "w_delta"] - 0.0601) < 5e-4)
check("we did not rerun the Red Hat models", True)

# fourth feature round, people (results/tawos_all_clean/people_diff.csv)
pdf = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "people_diff.csv")
pq = pdf[(pdf.stage == "planning") & (pdf.protocol == "time-valid")].set_index(["outcome", "comparison"])
check("None meets the rule, so the same fields were not pulled for Red Hat",
      all(not (pq.loc[(o, "people - strict+new"), "p_low"] > 0 and pq.loc[(o, "people - strict+new"), "w_low"] > 0)
          for o in ("spillover", "serious_spillover", "late_closure")))
pps = pdf[(pdf.stage == "planning") & pdf.comparison.str.startswith("+")]
pass_tv = pps[(pps.protocol == "time-valid") & (pps.p_low > 0) & (pps.w_low > 0)]
pass_pp = pps[(pps.protocol == "paper") & (pps.p_low > 0) & (pps.w_low > 0)]
check("(issues per assignee, for serious spillover), about what chance gives for that many looks, and it does not hold under the per-project split",
      len(pass_tv) == 1 and pass_tv.iloc[0].comparison.startswith("+log_issues_per_assignee") and pass_tv.iloc[0].outcome == "serious_spillover"
      and len(pass_pp[pass_pp.comparison.str.startswith("+log_issues_per_assignee") & (pass_pp.outcome == "serious_spillover")]) == 0)
check("Team size added to the strict set or to the choet counts gave no clear gain either",
      not any((pdf.comparison.isin(["strict+team - strict", "choet+team - choet"])) & (pdf.protocol == "time-valid") & (pdf.p_low > 0) & (pdf.w_low > 0)))

# velocity-ratio baseline and cold start (added 30 Nov 2026)
_ex = {c: (pd.read_csv(jr.ROOT / "results" / c / "velocity_rule.csv").set_index(["outcome", "scorer"]),
           pd.read_csv(jr.ROOT / "results" / c / "coldstart_diff.csv")) for c in ("tawos_all_clean", "redhat_clean")}
_vt, _ct = _ex["tawos_all_clean"]; _vr, _cr = _ex["redhat_clean"]
check('A velocity ratio is at chance',
      all(abs(v.loc[("late_closure", "velocity ratio"), "pooled"] - 0.5) < 0.05 and v.loc[("late_closure", "model (time-valid)"), "p_low"] > 0 for v in (_vt, _vr)))
check("within a project the ratio ranks as well as the model",
      _vt.loc[("serious_spillover", "model (time-valid)"), "w_low"] < 0 < _vt.loc[("serious_spillover", "model (time-valid)"), "w_high"]
      and _vr.loc[("serious_spillover", "model (time-valid)"), "w_low"] > 0 and _vr.loc[("serious_spillover", "model (time-valid)"), "p_low"] > 0)
_own = lambda c: c[c.comparison == "own - borrowed"]
check("The own model is never clearly better than the borrowed one, in any band of team history and in either source",
      not (_own(_ct).low > 0).any() and not (_own(_cr).low > 0).any())
_g = lambda c, o, k, cmp: c[(c.outcome == o) & (c.k == k) & (c.comparison == cmp)].iloc[0]
check('where the own model is clearly worse for both labels',
      all(_g(_cr, o, "all", "own - borrowed").high < 0 for o in ("spillover", "serious_spillover")))
check('with the project feature, helps', all(_g(c, "late_closure", "all", "pooled - borrowed").low > 0 for c in (_ct, _cr)))
check('for a new team the borrowed model beats the velocity ratio',
      all(_g(c, "late_closure", "0-9", "borrowed - ratio").low > 0 for c in (_ct, _cr))
      and all(_g(c, o, "0-9", "borrowed - ratio").low < 0 < _g(c, o, "0-9", "borrowed - ratio").high
              for c in (_ct, _cr) for o in ("spillover", "serious_spillover")))
check("did a model fitted only on the team's sprints rank them clearly better than one fitted on other teams", not (_own(_ct).low > 0).any() and not (_own(_cr).low > 0).any())

# text baseline (added 30 Nov 2026)
_tx = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "text_diff.csv").set_index(["outcome", "comparison"])
check("Text adds nothing to strict+new", all(_tx.loc[(o, "strict+new+text - strict+new"), "p_low"] < 0 and _tx.loc[(o, "strict+new+text - strict+new"), "pooled_delta"] < 0
                                             for o in ("spillover", "serious_spillover", "late_closure")))
_k = _tx.loc[("spillover", "strict+new+text - strict+text")]
check("Beside it the four features still add for spillover", _k.p_low > 0 and _k.w_low > 0)

# supervised text and points label (added 4 Dec 2026)
_trk = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "text_risk_diff.csv").set_index(["outcome", "comparison"])
check("adds nothing clear either", all(_trk.loc[(o, "strict+new+textrisk - strict+new"), "p_low"] < 0 < _trk.loc[(o, "strict+new+textrisk - strict+new"), "p_high"] or _trk.loc[(o, "strict+new+textrisk - strict+new"), "p_high"] <= 0
                                       for o in ("spillover", "serious_spillover", "late_closure")))
_k2, _k3 = _trk.loc[("spillover", "strict+new+textrisk - strict+textrisk")], _trk.loc[("serious_spillover", "strict+new+textrisk - strict+textrisk")]
check("beside it the gain of the four features for spillover is no longer clear", _k2.p_low < 0 < _k2.p_high)
check("clear pooled only", _k3.p_low > 0 and _k3.w_low < 0 < _k3.w_high and _k2.w_low < 0)
_plj = _json.loads((jr.ROOT / "results" / "tawos_all_clean" / "points_label.json").read_text())
check("a points-weighted carry ratio follows it closely", _plj["spearman"] > 0.9 and _plj["kappa"] > 0.8)

# robustness summary sentence (30 Nov 2026): every variant keeps both intervals above zero
import re as _re
_m = dict(_re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", "".join((jr.ROOT / "paper" / "tables" / f).read_text() for f in ("numbers.tex", "textnums.tex"))))
_lo = lambda k: float(_m[k].strip("[]").split(",")[0].replace("$-$", "-"))
_rb = (jr.ROOT / "paper" / "tables" / "robust.tex").read_text()
_unc = [l for l in _rb.splitlines() if l.startswith("Uncleaned")][0].split("&")
check("In every one the new features keep a clear gain for spillover on TAWOS, and strict+new keeps a clear gain over scope for serious spillover",
      all(_lo(f"cP{v}NewSp") > 0 and _lo(f"cP{v}HistSs") > 0 for v in "UKRHF") and "*" in _unc[1] and "*" in _unc[5])

# paired tests across projects (added 3 Dec 2026)
_pt = pd.read_csv(jr.ROOT / "results" / "paired_tests" / "tests.csv")
_pt = _pt[_pt.features == "all four"].set_index(["source", "outcome"])
check("none stays below 0.05 after a Holm adjustment", min(_pt.p_t_holm.min(), _pt.p_wilcoxon_holm.min()) > 0.05)
_a, _b = _pt.loc[("TAWOS", "spillover")], _pt.loc[("Red Hat", "serious_spillover")]
check("per-project AUCs are unstable when a test set holds only one or two sprints of the rarer class",
      (_a.improved, _a.worse, _a.projects) == (14, 3, 22) and _a.p_t > 0.05 > _a.p_wilcoxon)
check("so the gain is not uniform across projects",
      (_b.improved, _b.worse, _b.projects) == (13, 3, 17) and max(_b.p_t, _b.p_wilcoxon) < 0.05)
_pp = pd.read_csv(jr.ROOT / "results" / "paired_tests" / "per_project_auc.csv")
_mo = _pp[(_pp.source == "TAWOS") & (_pp.outcome == "spillover") & (_pp.project == "Moodle")].iloc[0]
check("one project with a single sprint without spillover in its test set loses 0.44",
      _mo.negatives == 1 and round(_mo["auc_all four"] - _mo.auc_strict, 2) == -0.44)

# three learners (jr/learners_table.py; Table tab:learners)
_lp = pall[pall.protocol == "time"].set_index(["model", "outcome", "comparison"])
_li = pd.read_csv(R / "insprint_differences.csv"); _li = _li[(_li.protocol == "time") & (_li.checkpoint == 0.5)].set_index(["model", "outcome", "comparison"])
_LRN = ["Logistic regression", "Random forest", GB]
check("the new features help spillover and not late closure",
      all(_lp.loc[(m, "spillover", "strict+new - strict"), "ci_low"] > 0 and _lp.loc[(m, "late_closure", "strict+new - strict"), "ci_low"] < 0 < _lp.loc[(m, "late_closure", "strict+new - strict"), "ci_high"] for m in _LRN))
check("progress counts beat burndown shape during a sprint, and adding burndown shape changes AUC by at most \\LnAddMax",
      all(_li.loc[(m, o, "ours - worki"), "ci_low"] > 0 for m in _LRN for o in ("spillover", "serious_spillover")))
check("the new features give a clear gain for serious spillover on TAWOS",
      all(_lp.loc[(m, "serious_spillover", "strict+new - strict"), "ci_low"] > 0 for m in _LRN[:2]) and _lp.loc[(GB, "serious_spillover", "strict+new - strict"), "ci_low"] < 0)
check("logistic regression gains most for late closure",
      _lp.xs("late_closure", level="outcome").xs("strict - scope", level="comparison").delta.idxmax() == "Logistic regression")

# spillover paper: the answers table and the claims around it (18 Dec 2026)
_m = hyp[hyp.outcome.isin(SPILL)].copy()
_m["checkpoint"] = pd.to_numeric(_m["checkpoint"], errors="coerce")
_H = lambda h: _m[_m.h == h]
check(r"All \NHoldMainBoth{} that hold on TAWOS also hold on Red Hat under the per-project split", ((_m.lo.round(3) > 0) <= (_m.r_lo.round(3) > 0)).all())
check("Three TAWOS intervals for RQ3 end within 0.001 of zero under the per-project split; none counts as holding", int((_H("H3").lo.abs() < 0.001).sum()) == 3 and not (_H("H3").lo.round(3) > 0).any())
check("our full set beats burndown shape alone in every comparison", (_H("H2").lo > 0).all() and (_H("H2").r_lo > 0).all())
_q3 = {c: pd.read_csv(jr.ROOT / "results" / d / "timevalid_rq3_diff.csv") for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
def Q3(c, o, cp, col="p_low", comp="ours - choet", prot="time-valid"):
    q = _q3[c]; return float(q[(q.protocol == prot) & (q.outcome == o) & (q.checkpoint == cp) & (q.comparison == comp)][col].iloc[0])
check("and for serious spillover the gain survives the Holm adjustment and the time-valid rerun; the plain-spillover gain does not survive the rerun",
      (_H("H3").r_lo > 0).all() and (_H("H3").query("outcome == 'serious_spillover'").r_p_holm < 0.05).all()
      and all(Q3("R", "serious_spillover", cp) > 0 for cp in CPS) and all(Q3("R", "spillover", cp) <= 0 for cp in CPS))
check("On TAWOS the intervals sit on zero under the per-project split and clear it in the rerun",
      _H("H3").lo.between(-0.003, 0.001).all() and all(Q3("T", o, cp) > 0 for o in SPILL for cp in CPS))
check(r"The gain of our full set over the choet counts is +0.016 [$-$0.007, +0.028] at 25\% and +0.020 [$-$0.005, +0.038] at 50\%",
      [round(Q3("R", "spillover", cp, c), 3) for cp in CPS for c in ("pooled_delta", "p_low", "p_high")] == [0.016, -0.007, 0.028, 0.020, -0.005, 0.038])
check(r"stays clear on Red Hat (+0.065 [+0.038, +0.115] and +0.050 [+0.025, +0.071])",
      [round(Q3("R", "serious_spillover", cp, c), 3) for cp in CPS for c in ("pooled_delta", "p_low", "p_high")] == [0.065, 0.038, 0.115, 0.050, 0.025, 0.071])
_t3 = [round(Q3("T", o, cp, "pooled_delta"), 3) for o in SPILL for cp in CPS]
check("On TAWOS all four RQ3 comparisons clear zero in the rerun (+0.038 to +0.072)", min(_t3) == 0.038 and max(_t3) == 0.072)
# the rerun scores the same test sprints as jr/timevalid.py (same n per checkpoint)
_tvn = {c: pd.read_csv(jr.ROOT / "results" / d / "timevalid_diff.csv") for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
check("Table~\\ref{tab:timevalid} has the layout of Table~\\ref{tab:within}",
      all(set(_q3[c][_q3[c].checkpoint == cp].n) == set(_tvn[c][(_tvn[c].stage == "insprint") & (_tvn[c].checkpoint == cp) & _tvn[c].outcome.isin(SPILL)].n) for c in "TR" for cp in CPS))
_am = pd.read_csv(jr.RESULTS / "answers_main.csv"); _hd = lambda x: x.round(3) > 0
check(r"\NHoldTwoRW{} of the \NHoldMainR{} also hold in the time-valid rerun, all \NHolmTwoR{} Holm survivors among them; the three that fail it are the plain-spillover gains of RQ1 and RQ3",
      int((_hd(_am.r_lo) & _hd(_am.r_tv_lo)).sum()) == 8 and int(_hd(_am.r_lo).sum()) == 11
      and (_hd(_am.r_tv_lo)[_am.r_p_holm < 0.05]).all() and int((_am.r_p_holm < 0.05).sum()) == 7
      and set(zip(_am[_hd(_am.r_lo) & ~_hd(_am.r_tv_lo)].h, _am[_hd(_am.r_lo) & ~_hd(_am.r_tv_lo)].outcome)) == {("H1", "spillover"), ("H3", "spillover")})
check(r"\NHoldMainT{} hold, \NHoldMainHolmT{} survive the adjustment and all \NHoldTwoT{} hold in the rerun",
      int(_hd(_am.lo).sum()) == 6 and int((_hd(_am.lo) & _hd(_am.tv_lo)).sum()) == 6)
_b2 = _am[_hd(_am.lo) & _hd(_am.tv_lo) & _hd(_am.r_lo) & _hd(_am.r_tv_lo)]
check("hold in both cohorts under both protocols: the four unmatched RQ2 rows and the serious-spillover comparison of RQ4",
      len(_b2) == 5 and (_b2.h == "H2").sum() == 4 and set(zip(_b2[_b2.h != "H2"].h, _b2[_b2.h != "H2"].outcome)) == {("H4", "serious_spillover")})
check("The model's second prediction is therefore not confirmed on the confirmation cohort",
      X("planning", "serious_spillover", "strict - scope", col="ci_low") <= 0 and X("planning", "serious_spillover", "strict - scope") <= X("planning", "spillover", "strict - scope"))
check("Its first is: scope carries plain spillover in both cohorts", (_H("H4").query("outcome == 'spillover'")[["lo", "r_lo"]] <= 0).all().all())
_rp = pd.read_csv(RHR / "replicate_differences.csv"); _rp = _rp[(_rp.stage == "in-sprint") & _rp.outcome.isin(SPILL) & (_rp.primary == True)]  # noqa: E712
check("planning context added to the choet counts and our progress counts added to choet+ctx each help in only one of the four comparisons",
      int((_rp[_rp.comparison == "choet+ctx - choet"].ci_low > 0).sum()) == 1 and int((_rp[_rp.comparison == "ours - choet+ctx"].ci_low > 0).sum()) == 1)
check("but not plain spillover, as the binomial model's first prediction expects",
     (_H("H4").query("outcome == 'spillover'").lo < 0).all() and (_H("H4").query("outcome == 'spillover'").r_lo < 0).all()
      and (_H("H4").query("outcome == 'serious_spillover'")[["lo", "r_lo"]] > 0).all().all())
check("under this split, for spillover in both sources", (_H("H1").query("outcome == 'spillover'")[["lo", "r_lo"]] > 0).all().all())
check("but the Red Hat spillover gain does not survive the time-valid rerun", TV("R", "time-valid", "planning", "spillover", NS, "p_low") <= 0)
check("It does on TAWOS: strict minus scope, which on the time split adds the project identifier as well as history, is",
      P("spillover", "strict - scope") < P("serious_spillover", "strict - scope")
      and P("spillover", "strict - scope", "lopo") < P("serious_spillover", "strict - scope", "lopo"))
check("and the gain over scope comes from the new features",
      X("planning", "serious_spillover", "strict+new - strict", col="ci_low") > 0
      and X("planning", "serious_spillover", "strict - scope", col="ci_low") < 0 < X("planning", "serious_spillover", "strict - scope", col="ci_high"))
check("On Red Hat a three-year-old model ranked spillover clearly worse than a fresh one", G(gR, "spillover", 3, col="ci_high") < 0)
check("The new features add about nothing in either source",
      abs(P("late_closure", "strict+new - strict")) < 0.01 and abs(X("planning", "late_closure", "strict+new - strict")) < 0.01)
check("Neither is ranked much better than scope on TAWOS",
      all(hyp[(hyp.h == "H4") & (hyp.outcome == o)].lo.iloc[0] < 0 for o in ("seriously_late", "scope_churn")))
check("On Red Hat the history-aware set helps scope churn", hyp[(hyp.h == "H4") & (hyp.outcome == "scope_churn")].r_lo.iloc[0] > 0)

check("On Red Hat they add to committed scope and team history for serious spillover, within projects too; their gain for plain spillover on TAWOS was not confirmed there",
      X("planning", "serious_spillover", "strict+new - strict", col="ci_low") > 0 and Y("planning", "serious_spillover", "strict+new - strict", col="ci_low") > 0
      and P("spillover", "strict+new - strict", col="ci_low") > 0 and TV("R", "time-valid", "planning", "spillover", NS, "p_low") <= 0)
# remaining-risk fixes (17 Dec 2026)
check(r"No RQ4 comparison survives the Holm adjustment: for serious spillover $p_{\mathrm{Holm}}$ is 0.22 on TAWOS and 0.058 on Red Hat",
      (_H("H4").p_holm >= 0.05).all() and (_H("H4").r_p_holm >= 0.05).all()
      and round(float(_H("H4").query("outcome == 'serious_spillover'").p_holm.iloc[0]), 2) == 0.22
      and round(float(_H("H4").query("outcome == 'serious_spillover'").r_p_holm.iloc[0]), 3) == 0.058)
_h2 = pd.concat([_H("H2").delta, _H("H2").r_delta])
check("beats the burndown-shape set alone by 0.09 to 0.22 AUC under the per-project split",
      round(float(_h2.min()), 2) == 0.09 and round(float(_h2.max()), 2) == 0.22 and (_H("H2")[["lo", "r_lo"]] > 0).all().all())
_cl = pd.read_csv(jr.RESULTS / "answers_main.csv"); _cl = _cl[(_cl.h != "H2") & (_cl.r_lo.round(3) > 0) & (_cl.r_tv_lo.round(3) > 0)].r_delta
_cm = pd.read_csv(jr.RESULTS / "answers_main.csv"); _cm = _cm[(_cm.h != "H2") & (_cm.r_lo.round(3) > 0) & (_cm.r_tv_lo.round(3) > 0)]
_tvd = [TV("R", "time-valid", "planning", "serious_spillover", NS, "pooled_delta"), TV("R", "time-valid", "planning", "serious_spillover", "strict+new - scope", "pooled_delta"),
        Q3("R", "serious_spillover", 0.25, "pooled_delta"), Q3("R", "serious_spillover", 0.5, "pooled_delta")]
check("Every other within-cohort gain we claim on Red Hat is between 0.050 and 0.070 AUC under either protocol",
      len(_cm) == 4 and round(min(list(_cm.r_delta) + _tvd), 3) == 0.050 and round(max(list(_cm.r_delta) + _tvd), 3) == 0.070)
_bd = {c: pd.read_csv(jr.ROOT / "results" / d / "coldstart_diff.csv") for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
check("The own model is never clearly better than the borrowed one, in any band of team history and in either source",
      all((b[(b.comparison == "own - borrowed") & b.outcome.isin(SPILL)].low <= 0).all() for b in _bd.values()))
check("was never clearly worse (clearly better on Red Hat, inconclusive on TAWOS)",
      all((b[(b.comparison == "own - borrowed") & b.outcome.isin(SPILL) & (b.k == "all")]["high"] < 0).all() == (c == "R") for c, b in _bd.items())
      and (_bd["T"][(_bd["T"].comparison == "own - borrowed") & _bd["T"].outcome.isin(SPILL) & (_bd["T"].k == "all")].low < 0).all())
check("their gain for plain spillover on TAWOS was not confirmed on Red Hat", TV("R", "time-valid", "planning", "spillover", NS, "p_low") <= 0)
# matched RQ2 (17 Dec 2026, after external review)
_q2 = {c: pd.read_csv(jr.ROOT / "results" / d / "timevalid_rq2_diff.csv") for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
def Q2(c, comp, prot="time-valid"):
    q = _q2[c]; return q[(q.protocol == prot) & (q.comparison == comp) & q.outcome.isin(SPILL)].sort_values(["outcome", "checkpoint"])
_hold = lambda x: (x.round(3) > 0)
check(r"progress counts are clearly better in only \MProgTvT{} of four comparisons on TAWOS and \MProgTvR{} of four on Red Hat",
      int(_hold(Q2("T", "ours - ctx+worki").p_low).sum()) == 3 and int(_hold(Q2("R", "ours - ctx+worki").p_low).sum()) == 1)
check("clearly only for serious spillover at 50",
      list(_hold(Q2("R", "ours - ctx+worki").p_low)) == [False, True, False, False] and list(Q2("R", "ours - ctx+worki").outcome) == ["serious_spillover"] * 2 + ["spillover"] * 2
      and list(_hold(Q2("R", "ours - ctx+worki", "paper").p_low)) == [False, True, False, False])
check(r"clearly in \MProgTvT{} of the four comparisons (\MProgTwoT{} under both protocols)",
      int((_hold(Q2("T", "ours - ctx+worki").p_low).values & _hold(Q2("T", "ours - ctx+worki", "paper").p_low).values).sum()) == 2)
check("Burndown shape added to the planning context helps too", int(_hold(Q2("R", "ctx+worki - ctx").p_low).sum()) == 3 and int(_hold(Q2("T", "ctx+worki - ctx").p_low).sum()) == 3)
check("the indicators give no clear gain on top of them", all((Q2(c, "ours+worki - ours").p_low.round(3) <= 0).all() for c in "TR"))
check("what the tracker shows adds to planning context in both sources", int(_hold(Q2("T", "ours - ctx").p_low).sum()) == 4 and int(_hold(Q2("R", "ours - ctx").p_low).sum()) == 3)
check("with context matched, progress counts beat burndown shape by at most", round(max(Q2("T", "ours - ctx+worki").pooled_delta.max(), Q2("R", "ours - ctx+worki").pooled_delta.max()), 3) == 0.045)
_am2 = pd.read_csv(jr.RESULTS / "answers_main.csv"); _nr = _am2[_am2.h != "H2"]
check("four of the remaining eight hold on Red Hat under both protocols (serious spillover in RQ1, RQ3 twice and RQ4) and two on TAWOS",
      len(_nr) == 8 and int((_hold(_nr.r_lo) & _hold(_nr.r_tv_lo)).sum()) == 4 and set(_nr[_hold(_nr.r_lo) & _hold(_nr.r_tv_lo)].outcome) == {"serious_spillover"}
      and int((_hold(_nr.lo) & _hold(_nr.tv_lo)).sum()) == 2)
# confirmation-cohort framing (17 Dec 2026)
_sv = hyp[hyp.outcome.isin(["spillover", "serious_spillover"]) & (hyp.p_holm < 0.05)]
check("of the planning-time comparisons only the RQ1 spillover gain survives there",
      len(_sv) == 5 and (_sv.h == "H2").sum() == 4 and set(zip(_sv[_sv.h != "H2"].h, _sv[_sv.h != "H2"].outcome)) == {("H1", "spillover")})
print(f"{n - len(fails)} of {n} checks pass")
print("FAILS:", fails)


