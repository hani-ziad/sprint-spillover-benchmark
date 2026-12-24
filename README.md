# What Predicts Sprint Spillover Without Hindsight?

Code, results and paper for "What Predicts Sprint Spillover Without Hindsight? A Two-Source Benchmark of Feature Families on Public Jira Data" (Hani AbuSharkh and Salah Bouktif). The repository is standalone: the change-log reconstruction code of our earlier study is vendored under `prior/` (only path constants changed), and the eight-project development extract is under `data/raw/`. Every result is reported whatever it shows.

## What the paper is

A leakage-aware benchmark of sprint-spillover feature families on public Jira data (TAWOS and Red Hat), scored on the same sprints under the same protocol:

| Family | Source |
|---|---|
| Committed scope | issues, story points, sprint length |
| Planning-time team history and capacity | strict features of the earlier study |
| In-sprint progress counts | in-sprint features of the earlier study |
| Burndown shape | Worki-style R1 to R11, after Pérez Castillo et al. (2024), our reading |
| Prior-work iteration features | Choetkiertikul et al. (2018), the subset the data supports |
| Four new planning-time features | carried-in share, issue age, unestimated share, re-estimated share |

Outcomes in the paper: spillover and serious spillover. The code also scores late closure, seriously late and scope churn; the paper reports them in its supplementary material. Cohorts: every TAWOS project with 30+ usable sprints that passes the measurability check (26), the 17 Red Hat projects chosen by `data_export/redhat/SELECTION.md`, and the 10 MariaDB and MongoDB projects as an outside test.

## Folder

| Path | What it is |
|---|---|
| `data_export/` | SQL for the full TAWOS export (run on your MySQL copy of TAWOS). |
| `jr/data.py` | Builds the planning frame (one row per sprint) and the checkpoint frame (25% and 50%). |
| `jr/worki_features.py` | Worki-style R1 to R11, copied unchanged from the critique repository. |
| `jr/run.py` | Every experiment: planning-time, in-sprint, outside projects. Primary comparisons carry two bootstrap intervals. |
| `jr/theory_checks.py` | Checks every number in the theory section against the result files. |
| `paper/main.tex` | The paper in the IEEEtran journal class, assembled from `main_body.tex`. Inputs `theory.tex`, `tables/*.tex` and the figures, all generated from the results. |
| `paper/ieee_access/` | The same paper in the IEEE Access template (`access_paper.tex`) and the supplementary file (`supplement.tex`, `supplement.pdf`), written by `jr/build_access.py`. |
| `jr/theory_numbers.py`, `jr/tables.py`, `jr/figures.py` | Theory numbers and calibration, the paper's tables, and its figures, all from the result files. |
| `jr/spill_tables.py` | The spillover-only tables of the main text, the answers table (RQ1 to RQ4) and its counts. |
| `jr/confirm.py`, `jr/binomial.py` | The confirmation set (19 projects not in the development run) and the binomial and beta-binomial predictors. |
| `jr/paper_checks.py` | Checks every number typed into the paper's text against the result files. |
| `jr/within.py` | The main comparisons rescored with within-project AUC (pairs of sprints from the same project only). Added after the full run. |
| `jr/replicate.py` | Independent replication on Red Hat's public Jira: all 22 comparisons rerun there, and a TAWOS-trained model scored per Red Hat project (`transfer`). Added 14 Nov 2026. |
| `jr/decay.py` | Model ageing: loss of a model that is one to three years old against a fresh one, with a size-matched control. |
| `jr/round2.py` | Second feature round: calendar features, depth and haste, an issue-level model. A negative result: nothing held in both sources. |
| `jr/round3/` | Third feature round: issue status at sprint start and twelve more ideas. A negative result; scratch scripts kept for the record, see its README. |
| `jr/timevalid.py` | Time-valid rerun: the headline comparisons with every model trained only on sprints whose outcome was known before the test sprint's quarter; restricted transfer, organisation-level interval, weekday rule. Writes `paper/tables/timevalid.tex` and `tvnums.tex`. |
| `jr/visibility.py` | Share of each project's issue numbers that an anonymous reader cannot see (private, deleted or moved), both sources. |
| `data_export/redhat/` | Selection rule (`SELECTION.md`) and browser pull script (`pull_jira_cloud.js`) for the Red Hat cohort. |
| `results/dev_8projects/` | Development run on the current 8-project extract, used to test the code. Not the paper's results. |
| `prior/` | Vendored reconstruction code: `src` (Phase 1 loader, planning snapshot, labels), `phase2` (planning-time features, models), `phase3` (in-sprint progress features). |
| `data/raw/tawos_8projects/` | The eight-project TAWOS extract used for development. |
| `data/raw/external/` | The ten MariaDB and MongoDB projects (outside test only). Not in git; rebuild with `data_export/outside/`. See `data/raw/NOTICE.md`. |
| `data/prior_results/` | The four Phase 1 and Phase 4 result files that `jr/theory_checks.py` reads. |
| `data/raw/tawos_all/` | Not in git. The full export you make with `data_export/` (see below). |

## As-of resolution state (18 Dec 2026)

The frames decide whether an issue was resolved at a given time from its replayed resolution events (`jr/asof.py`), not from the last resolution date in the export. This is the default. `JR_ASOF=0` restores the export rule; the frames and results of that rule are kept in `data/*_export` and `results/*_export`. The paper's primary table is `results/<cohort>/tv_main.csv` (`python -m jr.timevalid_main`, once per cohort): twelve comparisons under the time-valid protocol with a Holm adjustment. `guide/Rebuild_Manual.docx` has the full run order.

## How to run

From this folder:

```
python -m jr.data                 # frames, about 30 seconds on 8 projects
python -m jr.run all              # every experiment, about two hours on 8 projects
```

For the full cohort, first make the export (next section). Then build the two frames the paper also reads (the 8-project frame, which tells `jr.confirm` which projects were used in development, and the uncleaned 29-project frame behind Fig. 2):

```
python -m jr.data                                     (no variables set: data/dev_8projects)
$env:JR_TAWOS_DIR="data/raw/tawos_all"; python -m jr.data   (data/tawos_all, before the measurability check)
```

Then, for the paper's cohort:

```
$env:JR_TAWOS_DIR="data/raw/tawos_all"     (PowerShell, the VS Code default; in cmd: set JR_TAWOS_DIR=data/raw/tawos_all)
$env:JR_EXCLUDE_UNRECORDED="1"             (the paper's cohort: drops the 3 projects that fail the measurability check)
python -m jr.data
python -m jr.run all              # about two hours; resumes where it stopped if interrupted
python -m jr.theory_numbers       # theory numbers and calibration
python -m jr.confirm              # confirmation set, about 20 minutes
python -m jr.binomial             # binomial and beta-binomial predictors
python -m jr.binomial confirm     # the same on the confirmation set
python -m jr.decision_fixed       # cross-stage break-even under a fixed warning cost (supplement S3), about 2 minutes
python -m jr.fallbacks            # how often the replay falls back on an exported value (both cohorts)
python -m jr.timevalid_nofallback # the twelve main comparisons on fallback-free test sprints (both cohorts)
python -m jr.timevalid_learners   # the twelve main comparisons with logistic regression and a random forest (both cohorts)
python -m jr.timevalid_balanced   # RQ1 and RQ4 at other thresholds of the carry ratio (20%, 50%, median); add 'base' for the 30% positive rate
python -m jr.timevalid_extra noest   # RQ1 without the two story-point features; 'median' for RQ2 and RQ3 on the median label
python -m jr.tv_tables            # main-text tables under the time-valid protocol and the threshold table
python -m jr.robust               # tuned model, calendar cut, warning budgets, net benefit, about 40 minutes
python -m jr.validate             # reconstruction consistency check and sprint-history coverage
python -m jr.robust history       # main comparisons on projects with good sprint-history coverage
python -m jr.timevalid_rq3        # RQ3 (ours - choet) under the time-valid protocol; run for TAWOS and Red Hat
python -m jr.hypotheses_fine      # the 22 comparisons with 10,000 resamples, for the Holm adjustment
python -m jr.within               # the main comparisons scored within projects only, about 15 seconds

# Red Hat replication (second source). Pull in the browser with data_export/redhat/pull_jira_cloud.js, save as
# data/raw/redhat_pull/redhat_pull.json, then:
python data_export/outside/convert_jira.py data/raw/redhat_pull/redhat_pull.json data/raw/redhat --all-boards OSPRH="Red Hat OSPRH" CNV="Red Hat CNV" ...   # all 17 keys, see SELECTION.md
JR_TAWOS_DIR=data/raw/redhat JR_EXCLUDE_UNRECORDED=1 python -m jr.data        # frames, about 30 s
JR_TAWOS_DIR=data/raw/redhat JR_EXCLUDE_UNRECORDED=1 python -m jr.replicate   # the 22 comparisons on Red Hat, about 60 min
JR_TAWOS_DIR=data/raw/redhat JR_EXCLUDE_UNRECORDED=1 python -m jr.within      # within-project on Red Hat
JR_TAWOS_DIR=data/raw/redhat JR_EXCLUDE_UNRECORDED=1 python -m jr.validate    # reconstruction check on Red Hat
python -m jr.replicate transfer   # (TAWOS settings) trained on TAWOS, scored per Red Hat project, about 15 min
python -m jr.visibility           # hidden-issue gaps, both sources
JR_TAWOS_DIR=data/raw/redhat JR_EXCLUDE_UNRECORDED=1 python -m jr.decay      # model ageing on Red Hat, about 2 min
python -m jr.decay                # (TAWOS settings) model ageing on TAWOS
JR_TAWOS_DIR=data/raw/redhat JR_EXCLUDE_UNRECORDED=1 python -m jr.round2     # second feature round on Red Hat, about 5 min
python -m jr.round2               # (TAWOS settings) second feature round on TAWOS, about 4 min
python -m jr.timevalid            # (TAWOS settings) time-valid rerun on TAWOS, about 15 min
python -m jr.timevalid transfer   # (TAWOS settings) transfer on Red Hat sprints after the TAWOS cutoff
JR_TAWOS_DIR=data/raw/redhat JR_EXCLUDE_UNRECORDED=1 python -m jr.timevalid   # the same on Red Hat, about 30 min
python -m jr.timevalid table      # table and text macros for the paper
# Later checks (TAWOS settings)
python -m jr.text_features        # issue text as it stood at each sprint start
python -m jr.text_tests           # unsupervised text baseline
python -m jr.text_risk_tests      # supervised text baseline, about 30 min
python -m jr.points_label         # spillover measured in story points, about 3 min
python -m jr.paired_tests         # paired t-test and Wilcoxon across projects
python -m jr.learners_table       # the three-learner table for the supplementary file
python -m jr.extra_numbers        # text macros for these checks
python -m jr.tables               # the paper's tables
python -m jr.macros               # every number in the paper's text
python -m jr.build_paper          # assembles paper/main.tex from main_body.tex (runs jr.split_tables and jr.spill_tables)
python -m jr.build_access         # the IEEE Access version and the supplementary file (paper/ieee_access/)
python -m jr.figures              # the paper's figures (fig_answers in the paper, fig_primary in the supplement)
python -m jr.theory_checks        # the theory identities
python -m jr.paper_checks         # every number in the paper's text
```

Then compile `paper/main.tex` (pdflatex twice). Edit `paper/main_body.tex`, not `main.tex`. Results for the paper's cohort are in `results/tawos_all_clean/`; `results/tawos_all/` is the uncleaned 29-project run, kept for comparison.

## Making the full TAWOS export

1. Open your TAWOS database in MySQL Workbench.
2. Run `data_export/01_count_sprints.sql` and save the result as `data_export/tawos_sprint_counts.csv` (done 7 Nov 2026: 36 projects, 32 with 30+ usable sprints, 29 after removing the three that overlap the outside set).
3. Run `data_export/02_export_all_projects.sql`. It writes three files into MySQL's secure_file_priv folder (`C:\ProgramData\MySQL\MySQL Server 8.0\Uploads\` by default). Move them to `data/raw/tawos_all/` as `tawos_sprint.csv`, `tawos_issue.csv` and `tawos_change_log.csv`.

Install with `pip install -r requirements.txt` (pinned to the versions of our run, Python 3.13). Seed 42.

A full step-by-step rebuild manual and an animated explainer of the paper are in `guide/`.

The MDPI (Information) version of the paper is built by `python -m jr.build_mdpi` into `paper/mdpi/`; it compiles in an Overleaf project made from the MDPI Article Template.
