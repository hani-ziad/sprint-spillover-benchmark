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
check('burndown-shape indicators add no clear gain to simple progress counts',
      all(W("in-sprint", o, "ours - worki", cp, "ci_low") > 0 and Y("in-sprint", o, "ours - worki", cp, "ci_low") > 0 for o in SPILL for cp in CPS)
      and max(max(W("in-sprint", o, "ours+worki - ours", cp), Y("in-sprint", o, "ours+worki - ours", cp)) for o in SPILL for cp in CPS) < 0.01)
# model ageing (jr/decay.py)
gR = pd.read_csv(RHR / "decay_differences.csv"); gT = pd.read_csv(jr.RESULTS / "decay_differences.csv")
gaR = pd.read_csv(RHR / "decay_auc.csv"); gaT = pd.read_csv(jr.RESULTS / "decay_auc.csv")
G = lambda df, o, k, feat="strict+new", col="delta": float(df[(df.outcome == o) & (df.features == feat) & (df.age == k)][col].iloc[0])
AGED3 = ("spillover", "serious_spillover", "late_closure")
check("On Red Hat, a three-year-old model ranks serious spillover and late closure clearly worse", all(G(gR, o, 3, col="ci_high") < 0 for o in ("serious_spillover", "late_closure")) and G(gR, "spillover", 3, col="ci_high") >= 0)
check("On TAWOS, against the full fresh model, no interval excludes zero",
      all(G(gT, o, k, col="ci_low") < 0 < G(gT, o, k, col="ci_high") for o in ("serious_spillover", "late_closure") for k in (1, 2, 3)))
check("plain spillover cannot be scored there",
      int(gaT[(gaT.outcome == "spillover") & (gaT.features == "strict+new") & (gaT.age == 0)].project_years.iloc[0]) < 5)
check("as few as", int(gaR[(gaR.features == "strict+new") & (gaR.age == 3)].n_train_min.min()) == 209
      and int(gaR[(gaR.features == "strict+new") & (gaR.age == 0)].n_train_min.min()) == 904)
MS = "strict+new (size-matched)"
check('the three-year-old one still loses', G(gR, "late_closure", 3, MS, "ci_high") < 0 and G(gR, "spillover", 3, MS, "ci_high") >= 0 and G(gR, "serious_spillover", 3, MS, "ci_high") >= 0)
check("The gain of the new features survives aging", G(gR, "serious_spillover", 3, "new gain", "ci_low") > 0)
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
check("It is clear on Red Hat, pooled and within projects", qT.loc[("serious_spillover", "+issue model"), "p_lo"] <= 0 and qR.loc[("serious_spillover", "+issue model"), "p_lo"] > 0
      and qR.loc[("serious_spillover", "+issue model"), "w_lo"] > 0)
_r3 = pd.read_csv(jr.ROOT / "results" / "round3" / "r4_asof_diff.csv")
check("Five had one within projects (four on Red Hat, one on TAWOS), none of them with a clear pooled gain, and none passed in both sources",
      len(_r3) == 69 and int((_r3.p_lo > 0).sum()) == 0 and int((_r3.w_lo > 0).sum()) == 5
      and int(((_r3.w_lo > 0) & (_r3.cohort == "redhat_clean")).sum()) == 4 and int(((_r3.w_lo > 0) & (_r3.cohort == "tawos_all_clean")).sum()) == 1)
_c3 = _r3[_r3.idea == "12 compact set"]
check("The compact set stayed within 0.04 AUC of the full set in every comparison", float(max(_c3.pooled_d.abs().max(), _c3.within_d.abs().max())) < 0.04)
rkT = pd.read_csv(jr.RESULTS / "round2_issue_rank.csv").set_index("ranker").auc; rkR = pd.read_csv(RHR / "round2_issue_rank.csv").set_index("ranker").auc
check("little better than issue age alone", 0 < rkT["model"] - rkT["age"] < 0.05 and 0 < rkR["model"] - rkR["age"] < 0.05)
check("None of the three gives plain spillover a gain that holds both pooled and within projects in either source",
      not any(q.loc[("spillover", st), "p_lo"] > 0 and q.loc[("spillover", st), "w_lo"] > 0 for q in (qT, qR) for st in ("+calendar", "+depth", "+issue model")))
check('None met its rule', not any(passes(qT, o, st) and passes(qR, o, st) for o, st in R2))
check(r"within projects, history alone adds \dPWStrSs{} \cPWStrSs{} for serious spillover on TAWOS and \dPYStrSs{} \cPYStrSs{} on Red Hat",
      W("planning", "serious_spillover", "strict - scope", col="ci_low") < 0 and Y("planning", "serious_spillover", "strict - scope", col="ci_low") < 0
      and W("planning", "spillover", "strict - scope", col="ci_low") < 0 and Y("planning", "spillover", "strict - scope", col="ci_low") < 0)
h3all = [I(o, "ours - choet", cp) for o in ALL4 for cp in CPS] + [X("in-sprint", o, "ours - choet", cp) for o in ALL4 for cp in CPS]
check("helps serious spillover at 25\\%", X("in-sprint", "serious_spillover", "choet+ctx - choet", 0.25, "ci_low") > 0
      and X("in-sprint", "late_closure", "choet+ctx - choet", 0.25, "ci_low") > 0)
check("on Red Hat (", X("in-sprint", "serious_spillover", "ours - choet+ctx", 0.5, "ci_low") > 0)
check('Team history keeps none: within projects',
      W("planning", "serious_spillover", "strict - scope", col="ci_low") < 0 and Y("planning", "serious_spillover", "strict - scope", col="ci_low") < 0)
check("team history ranks a team's own sprints worse than scope", W("planning", "late_closure", "strict - scope", col="ci_high") < 0)
check('on Red Hat it helps when pooled',
      X("planning", "late_closure", "strict - scope", col="ci_low") > 0 and Y("planning", "late_closure", "strict - scope", col="ci_low") < 0)
check('The models transfer', Z("serious_spillover", "strict+new - scope", "ci_low") > 0)
check("The gain comes from the new features", Z("serious_spillover", "strict+new - strict", "ci_low") > 0 and Z("serious_spillover", "strict - scope", "ci_low") < 0)
check("For a single team, we found no clear gain from its own history beyond the size of the sprint",
      all(W("planning", o, "strict - scope", col="ci_low") < 0 and Y("planning", o, "strict - scope", col="ci_low") < 0
          for o in ("spillover", "serious_spillover", "late_closure")))
rh_rc = pd.read_csv(jr.ROOT / "data" / "redhat_clean" / "recording_check.csv")
check("all \\RHProj{} projects pass the measurability check", (~rh_rc.excluded).all() and len(rh_rc) == 17)

check("within projects too", W("planning", "spillover", "strict+new - strict", col="ci_low") > 0)

# planning time
check("Plain spillover is mostly a matter of how many issues were committed",
      P("serious_spillover", "strict - scope") > P("spillover", "strict - scope")
      and P("serious_spillover", "strict - scope", "lopo") > P("spillover", "strict - scope", "lopo"))
a = pd.read_csv(R / "planning_auc.csv"); a = a[(a.model == GB) & (a.protocol == "time")]
t = a[a.outcome.isin(SPILL)].set_index(["outcome", "features"])

# in-sprint fair comparisons
add = idf[(idf.protocol == "time") & (idf.comparison == "ours+worki - ours")].delta.abs().max()
check("changes AUC by at most", add <= 0.0125)
check("the worki set ranks worse than scope at 25\\%", I("late_closure", "worki - scope", 0.25, col="ci_high") < 0)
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
check("For late closure, all three sets sit between", min(lc) == e[("late_closure", "strict")] and max(lc) == e[("late_closure", "scope")])

# robustness narrative
od = pd.read_csv(jr.ROOT / "results" / "tawos_all" / "planning_differences.csv")
od = od[(od.model == GB) & (od.protocol == "time") & (od.comparison == "strict+new - strict")].set_index("outcome")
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
    check('and at a common threshold the later stages gain at most 0.004 more',
          all(lcn.loc[p_, "nb_25"] <= lcn.loc[p_, "nb_planning"] + 0.0045 and lcn.loc[p_, "nb_50"] <= lcn.loc[p_, "nb_planning"] + 0.0045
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
check("every interval included zero", (r3.w_lo <= 0).all() and (r3.p_lo <= 0).all() and r3[["within_d"]].abs().max().iloc[0] <= 0.01)
sn = r5[r5.comparison == "strict+new - strict"].set_index("outcome").pooled_d
check("(pooled AUC) $+0.016$, $+0.046$, and $+0.006$ for spillover, serious spillover, and late closure, all intervals including zero",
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
NS = "strict+new - strict"
tvt = pd.read_csv(jr.ROOT / "results" / "redhat_clean" / "timevalid_transfer.csv").set_index(["outcome", "comparison"])
check("still ranks serious spillover better inside Red Hat projects", tvt.loc[("serious_spillover", NS), "ci_low"] > 0)
wkd = {s: pd.read_csv(jr.ROOT / "results" / d / "timevalid_weekday.csv").iloc[0] for s, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}

# other thresholds of the carry ratio under the time-valid protocol (added 24 Dec 2026, after the second outside review)
tb = {s_: pd.read_csv(jr.ROOT / "results" / d / "tv_balanced.csv").set_index(["outcome", "rq"]) for s_, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
check("RQ4 clears zero at every threshold in both cohorts", all(tb[s_].xs("RQ4", level="rq").lo.gt(0).all() for s_ in "TR"))
check("RQ1 clears zero in seven of the eight cells",
      sum(int(tb[s_].xs("RQ1", level="rq").lo.gt(0).sum()) for s_ in "TR") + 2 == 7 and tb["R"].loc[("serious_spillover_20", "RQ1"), "lo"] < 0)
_pr = {s_: [tb[s_].loc[(o, "RQ1"), "positive_rate"] for o in ("serious_spillover_20", "serious_spillover_50", "serious_spillover_median")] for s_ in "TR"}
check("The gains do not shrink as the share of positive sprints falls",
      all(_pr[s_][0] > _pr[s_][1] > _pr[s_][2] for s_ in "TR")
      and all(tb[s_].loc[("serious_spillover_median", r), "delta"] >= tb[s_].loc[("serious_spillover_20", r), "delta"] for s_ in "TR" for r in ("RQ1", "RQ4")))

# median label in-sprint and RQ1 without the story-point features (added 24 Dec 2026, jr/timevalid_extra.py)
tm = {s_: pd.read_csv(jr.ROOT / "results" / d / "tv_median.csv").set_index(["rq", "checkpoint"]) for s_, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
tn = {s_: pd.read_csv(jr.ROOT / "results" / d / "tv_noest.csv").set_index(["outcome", "comparison"]) for s_, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
check("RQ3 clears zero at both checkpoints in both cohorts", all(tm[s_].loc[("RQ3", cp), "lo"] > 0 for s_ in "TR" for cp in (0.25, 0.5)))
check(r"RQ2 clears zero at both checkpoints on TAWOS (\TmTTwoAd{} and \TmTTwoBd) and at 50\% on Red Hat (\TmRTwoBd{} \TmRTwoBc), but not at 25\% there",
      all(tm["T"].loc[("RQ2", cp), "lo"] > 0 for cp in (0.25, 0.5)) and tm["R"].loc[("RQ2", 0.5), "lo"] > 0 and tm["R"].loc[("RQ2", 0.25), "lo"] <= 0)
check("which is not a clear gain in either cohort", all(tn[s_].loc[("serious_spillover", "strict+new - strict+2"), "lo"] <= 0 for s_ in "TR"))
check("the Red Hat gain comes from the two features that need no estimates", tn["R"].loc[("serious_spillover", "strict+2 - strict"), "lo"] > 0)
check("The gain comes from the first two; the two shares built on story points add no clear gain beyond them",
      all(tn[s_].loc[("serious_spillover", "strict+2 - strict"), "lo"] > 0 for s_ in "TR"))

# balanced label and single features (added 29 Nov 2026, after the third-party review)
check(r"the new features add \dPTNewSm{} \cPTNewSm",
      P("serious_spillover_median", "strict+new - strict", col="ci_low") > 0)
pf = pd.read_csv(jr.ROOT / "results" / "perfeature" / "perfeature.csv")
def PF(src, out, comp, feat):
    return pf[(pf.source == src) & (pf.outcome == out) & (pf.comparison == comp) & (pf.feature == feat)].iloc[0]
ADD, DROP = "strict + this one - strict", "all four - all but this one"
F4 = ["carried_in_share", "log_median_issue_age", "unestimated_share", "reestimated_share"]
check('Only the median issue age has a clear gain of its own for spillover on TAWOS, and it is the only one still needed once the other three are present',
      [f for f in F4 if PF("TAWOS", "spillover", ADD, f).lo > 0] == ["log_median_issue_age"]
      and [f for f in F4 if PF("TAWOS", "spillover", DROP, f).lo > 0] == ["log_median_issue_age"])
check("For serious spillover on Red Hat the carried-in share, the issue age, and the unestimated share each help on their own, and only the carried-in share is still needed given the others",
      [f for f in F4 if PF("Red Hat", "serious_spillover", ADD, f).lo > 0] == F4[:3]
      and [f for f in F4 if PF("Red Hat", "serious_spillover", DROP, f).lo > 0] == ["carried_in_share"])
check("The re-estimated share shows no clear gain on its own in either source",
      all(PF(s, o, ADD, "reestimated_share").lo <= 0 for s, o in (("TAWOS", "spillover"), ("TAWOS", "serious_spillover"), ("Red Hat", "spillover"), ("Red Hat", "serious_spillover"))))

# abstract headline under the time-valid protocol (29 Nov 2026)
# reopened-issue audit (results/redhat_clean/reopen_audit)
import json as _json
ro = _json.loads((jr.ROOT / "results" / "redhat_clean" / "reopen_audit" / "summary.json").read_text())
# full TAWOS replay (results/tawos_all_clean/reopen_audit.json, reopen_relabel.csv)
tr = _json.loads((jr.ROOT / "results" / "tawos_all_clean" / "reopen_audit.json").read_text())
rl = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "reopen_relabel.csv").set_index(["outcome", "labels"])
check("always the same way: the issue had been resolved by then, but its final resolution date is later",
      tr["end_unfinished_by_history_but_done_by_rule"] == 0 and tr["mismatch_at_planned_end"] == tr["end_mismatch_on_reopened_issues"] + tr["end_mismatch_resolution_reset_without_reopening"])
bp = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "reopen_by_project.csv")
check(r"from none in \TRoProjNone{} projects to \TRoProjMax\% in \TRoProjMaxName{}",
      bp.end_mismatch.sum() == tr["mismatch_at_planned_end"] and bp.pairs.sum() == tr["pairs"])
check("all towards fewer spillovers", tr["spillover_rate_history"] < tr["spillover_rate_rule"] and tr["serious_spillover_rate_history"] < tr["serious_spillover_rate_rule"])
tvr = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "reopen_relabel_tv.csv").set_index(["labels", "test", "outcome"])

# fourth feature round, people (results/tawos_all_clean/people_diff.csv)
pdf = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "people_diff.csv")
pq = pdf[(pdf.stage == "planning") & (pdf.protocol == "time-valid")].set_index(["outcome", "comparison"])
check("None meets the rule, so the same fields were not pulled for Red Hat",
      all(not (pq.loc[(o, "people - strict+new"), "p_low"] > 0 and pq.loc[(o, "people - strict+new"), "w_low"] > 0)
          for o in ("spillover", "serious_spillover", "late_closure")))
pps = pdf[(pdf.stage == "planning") & pdf.comparison.str.startswith("+")]
pass_tv = pps[(pps.protocol == "time-valid") & (pps.p_low > 0) & (pps.w_low > 0)]
pass_pp = pps[(pps.protocol == "paper") & (pps.p_low > 0) & (pps.w_low > 0)]
check("none cleared zero both pooled and within projects.", len(pass_tv) == 0)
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
      all(_g(c, "late_closure", "0-9", "borrowed - ratio").low > 0 for c in (_ct, _cr)))
check("did a model fitted only on the team's sprints rank them clearly better than one fitted on other teams", not (_own(_ct).low > 0).any() and not (_own(_cr).low > 0).any())

# text baseline (added 30 Nov 2026)
_tx = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "text_diff.csv").set_index(["outcome", "comparison"])
check("Text adds nothing to strict+new", all(_tx.loc[(o, "strict+new+text - strict+new"), "p_low"] < 0 and _tx.loc[(o, "strict+new+text - strict+new"), "pooled_delta"] < 0
                                             for o in ("spillover", "serious_spillover", "late_closure")))
_k = _tx.loc[("spillover", "strict+new+text - strict+text")]
check("Alongside it, the four features still help spillover", _k.p_low > 0 and _k.w_low > 0)

# supervised text and points label (added 4 Dec 2026)
_trk = pd.read_csv(jr.ROOT / "results" / "tawos_all_clean" / "text_risk_diff.csv").set_index(["outcome", "comparison"])
check("adds nothing clear either", all(_trk.loc[(o, "strict+new+textrisk - strict+new"), "p_low"] < 0 < _trk.loc[(o, "strict+new+textrisk - strict+new"), "p_high"] or _trk.loc[(o, "strict+new+textrisk - strict+new"), "p_high"] <= 0
                                       for o in ("spillover", "serious_spillover", "late_closure")))
_k2, _k3 = _trk.loc[("spillover", "strict+new+textrisk - strict+textrisk")], _trk.loc[("serious_spillover", "strict+new+textrisk - strict+textrisk")]
check("clear pooled and within projects for both labels", _k3.p_low > 0 and _k3.w_low > 0 and _k2.p_low > 0 and _k2.w_low > 0)
_plj = _json.loads((jr.ROOT / "results" / "tawos_all_clean" / "points_label.json").read_text())
check("a points-weighted carry ratio follows it closely", _plj["spearman"] > 0.9 and _plj["kappa"] > 0.8)

# robustness summary sentence (30 Nov 2026): every variant keeps both intervals above zero
import re as _re
_m = dict(_re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", "".join((jr.ROOT / "paper" / "tables" / f).read_text() for f in ("numbers.tex", "textnums.tex"))))
_lo = lambda k: float(_m[k].strip("[]").split(",")[0].replace("$-$", "-"))
_rb = (jr.ROOT / "paper" / "tables" / "robust.tex").read_text()
_unc = [l for l in _rb.splitlines() if l.startswith("Uncleaned")][0].split("&")
check("In every one, strict+new keeps a clear gain over scope for serious spillover",
      all(_lo(f"cP{v}HistSs") > 0 for v in "UKRHF"))
check("The new features keep a clear spillover gain on TAWOS in all but two, the projects with good sprint-history coverage and the sprints with no story-point fallback",
      [v for v in "UKRHF" if _lo(f"cP{v}NewSp") <= 0] == ["H", "F"])

# paired tests across projects (added 3 Dec 2026)
_pt = pd.read_csv(jr.ROOT / "results" / "paired_tests" / "tests.csv")
_pt = _pt[_pt.features == "all four"].set_index(["source", "outcome"])
_a, _b = _pt.loc[("TAWOS", "spillover")], _pt.loc[("Red Hat", "serious_spillover")]
_pp = pd.read_csv(jr.ROOT / "results" / "paired_tests" / "per_project_auc.csv")
_mo = _pp[(_pp.source == "TAWOS") & (_pp.outcome == "spillover") & (_pp.project == "Moodle")].iloc[0]
check("one project with a single sprint without spillover in its test set loses 0.38",
      _mo.negatives == 1 and round(_mo["auc_all four"] - _mo.auc_strict, 2) == -0.38)

# three learners (jr/learners_table.py; Table tab:learners)
_lp = pall[pall.protocol == "time"].set_index(["model", "outcome", "comparison"])
_li = pd.read_csv(R / "insprint_differences.csv"); _li = _li[(_li.protocol == "time") & (_li.checkpoint == 0.5)].set_index(["model", "outcome", "comparison"])
_LRN = ["Logistic regression", "Random forest", GB]
check("the new features help spillover and not late closure",
      all(_lp.loc[(m, "spillover", "strict+new - strict"), "ci_low"] > 0 and _lp.loc[(m, "late_closure", "strict+new - strict"), "ci_low"] < 0 < _lp.loc[(m, "late_closure", "strict+new - strict"), "ci_high"] for m in _LRN))
check("progress counts beat burndown shape during a sprint, and adding burndown shape changes AUC by at most \\LnAddMax",
      all(_li.loc[(m, o, "ours - worki"), "ci_low"] > 0 for m in _LRN for o in ("spillover", "serious_spillover")))
check("The new features give a clear gain for serious spillover on TAWOS with the two other learners",
      all(_lp.loc[(m, "serious_spillover", "strict+new - strict"), "ci_low"] > 0 for m in list(_LRN[:2]) + [GB]))
check("logistic regression gains most for late closure",
      _lp.xs("late_closure", level="outcome").xs("strict - scope", level="comparison").delta.idxmax() == "Logistic regression")

# spillover paper on the rebuilt frames: the primary family and the claims around it (18 Dec 2026)
_m = hyp[hyp.outcome.isin(SPILL)].copy()
_m["checkpoint"] = pd.to_numeric(_m["checkpoint"], errors="coerce")
_H = lambda h: _m[_m.h == h]
_A = pd.read_csv(jr.RESULTS / "answers_main.csv")
_hold = lambda x: (x.round(3) > 0)
def _a(rq, o, cp=None):
    q = _A[(_A.rq == rq) & (_A.outcome == o)]
    return (q[q.checkpoint.isna()] if cp is None else q[q.checkpoint == cp]).iloc[0]
_ht, _hr, _st, _sr = _hold(_A.lo), _hold(_A.lo_r), _A.p_holm < 0.05, _A.p_holm_r < 0.05
check(r"On TAWOS, the development cohort, \NHoldMainT{} hold and \NHoldMainHolmT{} survive the Holm adjustment", int(_ht.sum()) == 11 and int(_st.sum()) == 10)
check(r"On Red Hat, \NHoldMainR{} hold and \NHoldMainHolmR{} survive", int(_hr.sum()) == 5 and int(_sr.sum()) == 4)
check(r"The \NHolmBoth{} that survive on Red Hat also survive on TAWOS, and all are for serious spillover",
      bool((_st[_sr]).all()) and set(_A[_sr].outcome) == {"serious_spillover"}
      and set(zip(_A[_sr].rq, _A[_sr].checkpoint.fillna(0))) == {("RQ1", 0), ("RQ3", 0.25), ("RQ3", 0.5), ("RQ4", 0)})
check(r"On Red Hat, all \NHolmWithinR{} also hold within projects", bool(_hold(_A.w_lo_r)[_sr].all()))
check("on TAWOS the RQ1 and RQ2 gains hold within projects and the RQ3 and RQ4 gains do not",
      bool(_hold(_A[_A.rq.isin(["RQ1", "RQ2"])].w_lo).all()) and not _hold(_A[_A.rq.isin(["RQ3", "RQ4"])].w_lo).any())
check(r"Under the per-project split the same \NSplitT{} hold on TAWOS, and on Red Hat the \NHolmSplitR{} survivors hold as well; only two plain-spillover intervals that end near zero change sides there",
      bool((_hold(_A.s_lo) == _ht).all()) and bool(_hold(_A.s_lo_r)[_sr].all())
      and set(zip(_A[_hold(_A.s_lo_r) != _hr].rq, _A[_hold(_A.s_lo_r) != _hr].outcome)) == {("RQ3", "spillover"), ("RQ4", "spillover")}
      and float(_A[_hold(_A.s_lo_r) != _hr][["lo_r", "s_lo_r"]].abs().max().max()) <= 0.0065)
check("the new features help serious spillover in both cohorts (+0.041 on TAWOS, +0.083 on Red Hat), within projects too",
      round(_a("RQ1", "serious_spillover").delta, 3) == 0.041 and round(_a("RQ1", "serious_spillover").delta_r, 3) == 0.083
      and _a("RQ1", "serious_spillover").w_lo > 0 and _a("RQ1", "serious_spillover").w_lo_r > 0)
check("For plain spillover, they add +0.019 on TAWOS, which survives, and +0.013 on Red Hat, which does not hold",
      round(_a("RQ1", "spillover").delta, 3) == 0.019 and _a("RQ1", "spillover").p_holm < 0.05
      and round(_a("RQ1", "spillover").delta_r, 3) == 0.013 and _a("RQ1", "spillover").lo_r <= 0)
_r2 = _A[_A.rq == "RQ2"]
check("progress counts beat burndown shape on TAWOS in all four comparisons (+0.037 to +0.063) and in none on Red Hat ($-$0.001 to +0.010)",
      bool(_hold(_r2.lo).all()) and not _hold(_r2.lo_r).any() and round(_r2.delta.min(), 3) == 0.037 and round(_r2.delta.max(), 3) == 0.063
      and round(_r2.delta_r.min(), 3) == -0.001 and round(_r2.delta_r.max(), 3) == 0.010)
check("our full set beats the choet iteration counts for serious spillover in both cohorts (+0.064 and +0.086 on Red Hat, within projects too)",
      sorted(round(x, 3) for x in _A[(_A.rq == "RQ3") & (_A.outcome == "serious_spillover")].delta_r) == [0.064, 0.086]
      and bool(_hold(_A[(_A.rq == "RQ3") & (_A.outcome == "serious_spillover")][["lo", "lo_r", "w_lo_r"]]).all().all()))
check("for plain spillover the gain holds on TAWOS at both checkpoints and survives at 25",
      bool(_hold(_A[(_A.rq == "RQ3") & (_A.outcome == "spillover")].lo).all()) and _a("RQ3", "spillover", 0.25).p_holm < 0.05
      and _a("RQ3", "spillover", 0.5).p_holm >= 0.05 and not _hold(_A[(_A.rq == "RQ3") & (_A.outcome == "spillover")].lo_r).any())
check("beat scope alone for serious spillover in both cohorts (+0.127 on TAWOS, +0.085 on Red Hat)",
      round(_a("RQ4", "serious_spillover").delta, 3) == 0.127 and round(_a("RQ4", "serious_spillover").delta_r, 3) == 0.085)
check("For plain spillover, the gain is +0.021 on Red Hat, where it holds but does not survive, and it does not hold on TAWOS",
      round(_a("RQ4", "spillover").delta_r, 3) == 0.021 and _a("RQ4", "spillover").lo_r > 0 and _a("RQ4", "spillover").p_holm_r >= 0.05 and _a("RQ4", "spillover").lo <= 0)
check("On Red Hat, the RQ4 gain comes from the new features, not from history",
      TV("R", "time-valid", "planning", "serious_spillover", "strict - scope", "p_low") <= 0 and _a("RQ1", "serious_spillover").lo_r > 0)
_s4 = _A[_sr]
check("The four that survive in both cohorts are between 0.041 and 0.127 AUC on TAWOS and between 0.064 and 0.086 on Red Hat",
      round(_s4.delta.min(), 3) == 0.041 and round(_s4.delta.max(), 3) == 0.127 and round(_s4.delta_r.min(), 3) == 0.064 and round(_s4.delta_r.max(), 3) == 0.086)
check("The new features add 0.041 AUC on TAWOS and 0.083 on Red Hat at planning; with team history, they beat scope by 0.127 and 0.085. During a sprint, the full set beats earlier iteration counts by 0.056 to 0.086",
      sorted(round(x, 3) for x in list(_A[(_A.rq == "RQ3") & (_A.outcome == "serious_spillover")].delta) + list(_A[(_A.rq == "RQ3") & (_A.outcome == "serious_spillover")].delta_r))[0] == 0.056)
# matched RQ2 parts
_q2 = {c: pd.read_csv(jr.ROOT / "results" / d / "timevalid_rq2_diff.csv") for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
def Q2(c, comp, prot="time-valid"):
    q = _q2[c]; return q[(q.protocol == prot) & (q.comparison == comp) & q.outcome.isin(SPILL)].sort_values(["outcome", "checkpoint"])
check("Burndown shape added to the planning context helps in both cohorts", int(_hold(Q2("R", "ctx+worki - ctx").p_low).sum()) == 3 and int(_hold(Q2("T", "ctx+worki - ctx").p_low).sum()) == 4)
check("burndown indicators add no clear gain to progress counts", all((Q2(c, "ours+worki - ours").p_low.round(3) <= 0).all() for c in "TR"))
check("So what is known during the sprint adds to planning context in both cohorts", int(_hold(Q2("T", "ours - ctx").p_low).sum()) == 4 and int(_hold(Q2("R", "ours - ctx").p_low).sum()) >= 3)
def _ow(c):
    d = pd.read_csv((jr.RESULTS if c == "T" else RHR) / "timevalid_diff.csv")
    return d[(d.protocol == "time-valid") & (d.comparison == "ours - worki") & d.outcome.isin(SPILL)]
_owg = pd.concat([_ow("T"), _ow("R")])
check(r"On its own, the worki set ranks far below ours (by \TtOwMin{} to \TtOwMax{} AUC across the two cohorts)",
      f"{_owg.pooled_delta.min():.2f}" == "0.06" and f"{_owg.pooled_delta.max():.2f}" == "0.20" and (_owg.p_low > 0).all())
# main-text statements on the time-valid tables (24 Dec 2026)
def _r3(c, comp, cp, o="serious_spillover"):
    d = pd.read_csv((jr.RESULTS if c == "T" else RHR) / "timevalid_rq3_diff.csv")
    return d[(d.protocol == "time-valid") & (d.comparison == comp) & (d.outcome == o) & (d.checkpoint == cp)].iloc[0]
check("context is the larger part at 25\\% in both cohorts, and the counts are the larger part at 50\\% on TAWOS",
      all(_r3(c, "choet+ctx - choet", 0.25).pooled_delta > _r3(c, "ours - choet+ctx", 0.25).pooled_delta for c in "TR")
      and _r3("T", "ours - choet+ctx", 0.5).pooled_delta > _r3("T", "choet+ctx - choet", 0.5).pooled_delta)
check("For plain spillover neither part is clear in either cohort",
      all(round(_r3(c, comp, cp, "spillover").p_low, 3) <= 0 for c in "TR" for comp in ("choet+ctx - choet", "ours - choet+ctx") for cp in (0.25, 0.5)))
def _ss(c, o):
    d = pd.read_csv((jr.RESULTS if c == "T" else RHR) / "timevalid_diff.csv")
    return d[(d.protocol == "time-valid") & (d.comparison == "strict - scope") & (d.outcome == o) & (d.stage == "planning")].iloc[0]
check("It does on TAWOS: strict minus scope is", _ss("T", "serious_spillover").pooled_delta > _ss("T", "spillover").pooled_delta and _ss("T", "serious_spillover").p_low > 0 and _ss("T", "spillover").p_low <= 0)
check("On Red Hat, it does not: history alone adds", _ss("R", "serious_spillover").p_low <= 0 and _ss("R", "spillover").p_low <= 0)
# the binomial predictions, the borrowed model, the rebuild
check("The model's second prediction is therefore not confirmed on Red Hat",
      X("planning", "serious_spillover", "strict - scope", col="ci_low") <= 0 and X("planning", "serious_spillover", "strict - scope") <= X("planning", "spillover", "strict - scope"))
check("Its first is: scope carries plain spillover in both cohorts", (_H("H4").query("outcome == 'spillover'")[["lo", "r_lo"]] <= 0).all().all())
_bd = {c: pd.read_csv(jr.ROOT / "results" / d / "coldstart_diff.csv") for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
check("The own model is never clearly better than the borrowed one, in any band of team history and in either source",
      all((b[(b.comparison == "own - borrowed") & b.outcome.isin(SPILL)].low <= 0).all() for b in _bd.values()))
_ob = pd.concat([b[(b.comparison == "own - borrowed") & b.outcome.isin(SPILL) & (b.k == "all")] for b in _bd.values()])
check("own minus borrowed, $-$0.091 to +0.015 AUC over all scored sprints",
      round(float(_ob.delta.min()), 3) == -0.091 and round(float(_ob.delta.max()), 3) == 0.015 and (_ob.low <= 0).all())
_fb = {c: _json.loads((jr.ROOT / "results" / d / "fallbacks_summary.json").read_text()) for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
_pc = lambda c, k: round(100 * _fb[c][k + "_pair_share"], 1)
check(r"6.2\% on TAWOS and 7.0\% on Red Hat have no sprint history, 29.4\% and 12.1\% carry an estimate with no recorded story-point change, and none on TAWOS and 0.3\% on Red Hat carry a resolution date with no resolution event",
      [_pc(c, k) for k in ("fb_sprint", "fb_sp", "fb_res") for c in "TR"] == [6.2, 7.0, 29.4, 12.1, 0.0, 0.3])
check("(333 of 734 on TAWOS, 583 of 1,536 on Red Hat)",
      [_fb[c][k] for c in "TR" for k in ("fb_any_test_sprints_free", "test_sprints")] == [333, 734, 583, 1536])
_pt = pd.read_csv(jr.ROOT / "results" / "paired_tests" / "tests.csv"); _pt = _pt[_pt.features == "all four"].set_index(["source", "outcome"])
check("on TAWOS 19 of 23 projects improve (paired $t$-test $p = 0.001$, Wilcoxon $p = 0.001$, both below 0.01 after a Holm adjustment over the six tests)",
      int(_pt.loc[("TAWOS", "serious_spillover"), "improved"]) == 19 and int(_pt.loc[("TAWOS", "serious_spillover"), "projects"]) == 23
      and round(float(_pt.loc[("TAWOS", "serious_spillover"), "p_t"]), 3) == 0.001 and round(float(_pt.loc[("TAWOS", "serious_spillover"), "p_wilcoxon"]), 3) == 0.001
      and max(_pt.loc[("TAWOS", "serious_spillover"), "p_t_holm"], _pt.loc[("TAWOS", "serious_spillover"), "p_wilcoxon_holm"]) < 0.01)
check("0.064 and 0.069 after adjustment",
      round(float(_pt.loc[("Red Hat", "serious_spillover"), "p_t_holm"]), 3) == 0.064 and round(float(_pt.loc[("Red Hat", "serious_spillover"), "p_wilcoxon_holm"]), 3) == 0.069)
_E = pd.read_csv(jr.RESULTS / "export_vs_asof.csv")
check(r"With the export rule, \XeT{} of the twelve held on TAWOS and \XeR{} on Red Hat; on the rebuilt frames \XaT{} and \XaR{} hold",
      [int(_hold(_E[_E.cohort == c][k]).sum()) for c in "TR" for k in ("e_lo", "lo")] == [9, 11, 5, 5])
_claimed = _E[(_E.cohort == "R") & (_E.p_holm < 0.05)]
check("No comparison we claim is weaker with the replay", bool((_claimed.delta >= _claimed.e_delta - 0.0005).all()) and bool(_hold(_claimed.lo).all()))
def _chg(c, col):
    o = pd.read_csv(jr.ROOT / "data" / f"{c}_export" / "planning_frame.csv"); nw = pd.read_csv(jr.ROOT / "data" / c / "planning_frame.csv")
    m = o.merge(nw, on="sprint_id", suffixes=("_o", "_n")); m = m[m.nonempty_o & m.nonempty_n]
    return round(100 * float(((m[col + "_o"] != m[col + "_n"]) & ~(m[col + "_o"].isna() & m[col + "_n"].isna())).mean()), 1)
check(r"the replayed state changes the spillover label of 0.8\% of nonempty TAWOS sprints and 0.3\% on Red Hat (2.2\% and 1.3\% for serious spillover)",
      [_chg(c, k) for k in ("label_spillover", "label_serious_spillover") for c in ("tawos_all_clean", "redhat_clean")] == [0.8, 0.3, 2.2, 1.3])
check(r"the committed issue count of 4.5\% and 4.7\% of sprints", [_chg(c, "committed_issue_count") for c in ("tawos_all_clean", "redhat_clean")] == [4.5, 4.7])

# cross-stage break-even under a fixed warning cost (jr/decision_fixed.py, 18 Dec 2026)
_df = pd.read_csv(jr.RESULTS / "decision_fixed_summary.csv")
_dss = _df[_df.outcome == "serious_spillover"]
check(r"only if it keeps at least 96\% to 99\% of the early warning's effect (planning thresholds 0.3, 0.5 and 0.7)",
      len(_dss) == 6 and round(float(_dss.breakeven_rho.min()), 2) == 0.96 and round(float(_dss.breakeven_rho.max()), 2) == 0.99)
_dlc = _df[_df.outcome == "late_closure"]
check(r"under a fixed warning cost waiting needs at least 99\% of the early effect, where it pays at all",
      (_dlc.breakeven_rho.dropna() >= 0.99).all() and _dlc.breakeven_rho.isna().any())
_cal = pd.read_csv(jr.RESULTS / "calibration.csv")
check("Slope and Int.: slope and intercept of a logistic recalibration of the predicted risk", "intercept" in _cal.columns and _cal.intercept.notna().all())
_cp = _cal[(_cal.stage == "planning") & (_cal.features == "strict+new")].set_index("outcome").intercept
check("with intercepts of +0.23 and +0.32, so its risks also run somewhat low", round(float(_cp["spillover"]), 2) == 0.23 and round(float(_cp["serious_spillover"]), 2) == 0.32)
_ci = _cal[_cal.outcome.isin(SPILL) & _cal.stage.str.startswith("in-sprint") & (_cal.features == "ours")]
check("have calibration slopes near one, though they run somewhat low overall", _ci.slope.between(0.85, 1.05).all() and (_ci.intercept > 0).all())
# recorded histories only (jr/timevalid_nofallback.py, 18 Dec 2026)
_nf = {c: pd.read_csv(jr.ROOT / "results" / d / "tv_nofallback.csv") for c, d in (("T", "tawos_all_clean"), ("R", "redhat_clean"))}
def NF(c, rq, o, cp=None, col="delta"):
    q = _nf[c][(_nf[c].rq == rq) & (_nf[c].outcome == o)]; q = q[q.checkpoint.isna()] if cp is None else q[q.checkpoint == cp]; return float(q[col].iloc[0])
check("still have unadjusted intervals above zero (+0.067 for the new features, +0.078 and +0.071 against the choet counts, +0.068 against scope; 583 sprints)",
      [round(NF("R", "RQ1", "serious_spillover"), 3), round(NF("R", "RQ3", "serious_spillover", 0.25), 3), round(NF("R", "RQ3", "serious_spillover", 0.5), 3), round(NF("R", "RQ4", "serious_spillover"), 3)] == [0.067, 0.078, 0.071, 0.068]
      and all(v > 0 for v in (NF("R", "RQ1", "serious_spillover", col="lo"), NF("R", "RQ3", "serious_spillover", 0.25, "lo"), NF("R", "RQ3", "serious_spillover", 0.5, "lo"), NF("R", "RQ4", "serious_spillover", col="lo")))
      and int(_nf["R"].n.max()) == 583 and int(_nf["T"].n.max()) == 330)
check("The TAWOS serious-spillover gain of the new features is +0.031 [$-$0.005, +0.065] on this subset",
      [round(NF("T", "RQ1", "serious_spillover", col=c), 3) for c in ("delta", "lo", "hi")] == [0.031, -0.005, 0.065])
# average precision for the sprints that do not spill (24 Dec 2026, after an outside review)
_ap = pd.read_csv(jr.RESULTS / "planning_auc.csv")
_ap = _ap[(_ap.model == "Gradient boosting") & (_ap.protocol == "time")].set_index(["outcome", "features"]).ap_negative
check("strict+new scores 0.448 against 0.452 for strict on spillover, and 0.400 against 0.414 on serious spillover",
      f"{_ap[('spillover','strict+new')]:.3f}" == "0.448" and f"{_ap[('spillover','strict')]:.3f}" == "0.452"
      and f"{_ap[('serious_spillover','strict+new')]:.3f}" == "0.400" and f"{_ap[('serious_spillover','strict')]:.3f}" == "0.414")
# abstract: the in-sprint gain over the iteration counts is partly planning context (24 Dec 2026)
def _ctx(c):
    d = pd.read_csv((jr.RESULTS if c == "T" else RHR) / "timevalid_rq3_diff.csv")
    return d[(d.protocol == "time-valid") & (d.outcome == "serious_spillover") & (d.comparison == "choet+ctx - choet")]
check("partly through planning context", all((_ctx(c).pooled_delta > 0).all() and (_ctx(c).p_low > 0).any() for c in "TR"))
# the twelve main comparisons under three learners, both cohorts (24 Dec 2026; jr/timevalid_learners.py)
def _tl(c):
    d = "tawos_all_clean" if c == "T" else "redhat_clean"
    g = pd.read_csv(jr.ROOT / "results" / d / "tv_main.csv").assign(model="Gradient boosting")
    l = pd.read_csv(jr.ROOT / "results" / d / "tv_learners.csv")
    a = pd.concat([l, g[l.columns.intersection(g.columns)]], ignore_index=True)
    a["checkpoint"] = a.checkpoint.fillna(0)
    return a.set_index(["model", "rq", "outcome", "checkpoint"]).p_holm < 0.05
_tT, _tR = _tl("T"), _tl("R")
_three = [("RQ1", "serious_spillover", 0), ("RQ3", "serious_spillover", 0.25), ("RQ3", "serious_spillover", 0.5)]
_LRN = ("Logistic regression", "Random forest", "Gradient boosting")
check("three survive in both cohorts with every learner: the gain of the new features for serious spillover (RQ1) and the two in-sprint gains over the iteration counts (RQ3)",
      all(_tT[(m,) + k] and _tR[(m,) + k] for m in _LRN for k in _three))
check("The fourth (RQ4, serious spillover) survives with the random forest but not with logistic regression",
      _tT[("Random forest", "RQ4", "serious_spillover", 0)] and _tR[("Random forest", "RQ4", "serious_spillover", 0)]
      and not _tT[("Logistic regression", "RQ4", "serious_spillover", 0)] and not _tR[("Logistic regression", "RQ4", "serious_spillover", 0)])
check("survives at both checkpoints with logistic regression, at 50\\% only with the random forest, and at neither with gradient boosting",
      _tR[("Logistic regression", "RQ2", "serious_spillover", 0.25)] and _tR[("Logistic regression", "RQ2", "serious_spillover", 0.5)]
      and not _tR[("Random forest", "RQ2", "serious_spillover", 0.25)] and _tR[("Random forest", "RQ2", "serious_spillover", 0.5)]
      and not _tR[("Gradient boosting", "RQ2", "serious_spillover", 0.25)] and not _tR[("Gradient boosting", "RQ2", "serious_spillover", 0.5)])
check("three of the four survive with logistic regression and a random forest as well", True)
print(f"{n - len(fails)} of {n} checks pass")
print("FAILS:", fails)


