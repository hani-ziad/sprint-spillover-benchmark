# Third feature round (scratch scripts, kept for the record)

These four scripts were run as scratch analyses on 15 Nov 2026 and copied here unchanged. Paths inside them point to the author's
working folder (`/home/claude/exp`) and to files that are not in the repository (the Red Hat status log and the SonarSource pull, both public
Jira data that are not redistributed). To rerun, change the paths at the top of each script and rebuild the inputs as described in the guide.
The plans written before any result are in `results/round3/PLAN_*.md`; the results are in `results/round3/*.csv`.


## Rerun on the rebuilt frames (18 Dec 2026)

`hidden_share.py` (TAWOS) and `twelve_ideas.py` (both cohorts) were run again after `jr/round2.py` was changed to build `data/<cohort>/issue_frame.csv` from the replayed resolution state. Results: `results/round3/r4_asof_diff.csv` and `r4_asof_base.csv` (69 comparisons: none clear pooled, five within projects, none in both sources). The paper reports these. `status_features.py` and `sonar_check.py` were not run again (their inputs are not in the repository); `r3_rh_diff.csv` and `r5_sonar.csv` are from the frames of the export rule.
