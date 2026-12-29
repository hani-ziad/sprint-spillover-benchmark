# Third and fourth cohorts (SonarSource, ONAP): how projects are chosen (28 Dec 2026)

Written and committed before any issue history was pulled and before any label was computed.

## Why
Reviewers of the conference paper keep one objection that text cannot answer: the only outside test, Red Hat,
is a single organisation. We therefore add public Jira Cloud sites of other organisations that TAWOS does not cover.

## What was seen before this rule was fixed
A screening count on five public sites (sonarsource.atlassian.net, lf-onap.atlassian.net, liferay.atlassian.net,
perconadev.atlassian.net, mattermost.atlassian.net): per project, the number of issues ever in a sprint and the
number of those with story points. No sprint, change log or label was read. Counts of projects with at least 300
sprint issues: SonarSource 10, ONAP 16, Liferay 2, Percona 5, Mattermost 0.

## Sources
- SonarSource (one company, 10 candidate projects).
- ONAP (a Linux Foundation project staffed by many companies, 16 candidate projects).
Liferay (two very large projects shared by many teams) and Percona (five small projects) are not used: the unit of
analysis is the project, and neither gives enough projects for a project-level bootstrap. Mattermost has no candidate.

## Rule
The Red Hat rule (data_export/redhat/SELECTION.md) with one change:

1. Public projects with at least 300 issues that were ever in a sprint.
2. At least 100 closed sprints of at most 60 days whose visible issues are at least 80% the project's own.
3. At most 20% of those sprints shared with another project.
4. DROPPED: story points on at least 50% of the project's sprint issues. Neither site records story points widely
   (SonarSource almost none, ONAP 0 to 36%), so the rule would leave nothing. The story-point features are then
   mostly missing and are imputed as in the main protocol. The two headline comparisons (count against model, and
   in-sprint model against board rules) use issue counts.
5. Sprint-era issue-number gap no worse than the worst TAWOS project (0.68).
6. Not a TAWOS project.

If step 2 leaves fewer than five projects in a source, the threshold of 100 closed sprints is lowered ONCE to 50 for
that source, and this is reported. No other change is allowed after labels are computed.

## Analysis fixed in advance
Same code, same settings, same time-valid protocol, run separately per source. Reported whatever the outcome:
(a) count rule against Strict+4 for yes-or-no spillover and rollover (planning, 25%, 50%);
(b) in-sprint model against open count and open share for serious spillover and serious rollover (25%, 50%);
(c) Strict+4 against Strict and Scope at planning time.

## Amendment 1 (28 Dec 2026, after the sprint screen, before any change log was pulled or any label computed)

The sprint screen (Sprint field of each sprint issue, no change log, no outcome) gave these counts of closed sprints
of at most 60 days per candidate project (sprints shared with another project in brackets):

- SonarSource: SONAR 564 (21), ECHOES 85 (39), SLVS 26, SLCORE 20, SCAN4NET 20, SLI 15, MCP 13, SLVSCODE 13, SLE 7, SLLS 0.
- ONAP: POLICY 103 (0), HOLMES 85 (0), VVP 61 (2), VNFRQTS 56 (1), DCAEGEN2 47, AAI 33, AAF 31, DMAAP 30, OOM 28,
  SDC 24, APPC 23, CCSDK 20, CLAMP 20, SDNC 16, VFC 15, SO 13.

Under the rule, with the allowed lowering to 50 sprints, SonarSource gives one project (SONAR; ECHOES fails step 3)
and ONAP gives four. Neither source can carry a cohort of its own: a model per source and a bootstrap over one or
four projects would mean nothing. We therefore change the design, not the thresholds:

- ONE pooled "other organisations" cohort: every project from SonarSource, ONAP and Percona that passes steps 1 to 3
  with at least 50 closed sprints, plus steps 5 and 6. Percona is added back because the pooled design no longer
  needs many projects per source; its projects are screened with the same script before the pull. Liferay stays out
  (two projects shared by many teams, and a pull the size of Red Hat's).
- Models are fitted on this pooled cohort under the same time-valid protocol and settings.
- Because the cohort has few projects, project-bootstrap intervals are not meaningful. We report, per project and
  pooled, the AUC of the model and of each rule, and count in how many projects the model leads. Pooled intervals
  from the project bootstrap are reported for completeness and marked as unreliable.
- The cohort is reported whatever it shows, including if it contradicts the two main findings.

## Addendum 2 (28 Dec 2026, AFTER the third-cohort results were seen; exploratory)

The third cohort was scored as fixed above and its results stand as the pre-specified test. Three further analyses
are added afterwards. They are exploratory, fixed here before being run, and reported whatever they show.

1. Transfer (`jr/transfer_third.py`). The third cohort's own model has few training sprints, which may be why its
   early lead is unclear. We train the in-sprint model without the project feature on (A) TAWOS and Red Hat only and
   (B) TAWOS, Red Hat and the third cohort's own training sprints, always limited to sprints whose outcome was known
   before the test quarter, and score the same 242 test sprints with the same rules, labels and checkpoints. A is the
   main variant: no third-cohort sprint is used for training.
2. Refit bootstrap (`jr/refit_boot.py`). Projects are resampled and the model is REFITTED in every draw (200 draws),
   for the serious labels at 25%, TAWOS and Red Hat, so the interval includes the variance of fitting.
3. Calibration (`jr/refit_boot.py`). Brier skill score against the known training base rate, and calibration slope and
   intercept, for the same predictions.
Also run on the third cohort for completeness: the twelve planned comparisons and the refit on fully recorded sprints.

## Correction (28 Dec 2026)

The first pull of the third cohort kept only Sprint and Story Points events. The frames therefore fell back on the
export's last resolution date for every issue, while TAWOS and Red Hat replay the resolution history. This was found
after the results of the fixed analysis and of addendum 2 had been seen. The resolution history is now pulled
(`pull_resolution_log.js`, `convert_resolution_log.py`) and EVERY third-cohort analysis is run again unchanged.
The earlier results are kept in `results/other_clean_noreslog/`. The corrected results replace them whatever they show.

## Addendum 3 (28 Dec 2026, exploratory, fixed before running)

A small trained baseline (`jr/simple_model.py`): logistic regression on the open count and the open share only, and
logistic regression on the full in-sprint feature set, time-valid as the main model, serious labels at 25% and 50%,
all three cohorts, and transferred to the third cohort. Question: does the lead need boosting and 40 features?

## Confirmation test of the transferred early warning (28 Dec 2026, FIXED BEFORE ANY OF IT WAS RUN)

Hypothesis, taken from the exploratory transfer result: a model trained on TAWOS and Red Hat only ranks sprints of
unseen organisations by how much is left over better than the open count and the open share, 25% into the sprint.

- Projects: the eight MongoDB projects pulled in November 2026 (Compass, WiredTiger, Shell, Database Tools, and the
  Java, C, C++ and PHP drivers), chosen then for another purpose. MongoDB is in none of the three cohorts (the TAWOS
  MongoDB projects were set aside).
- What had been seen: sprint counts, and planning-time models for late closure, spillover and serious spillover on these projects. What had NOT
  been run: any in-sprint model or board rule, any rollover label, any model trained on Red Hat.
- Before the test, the resolution history is pulled, so that the replay is the same as for the three cohorts.
- Model: exactly variant A of `jr/transfer_third.py` (same features, settings, quarter rule, no project feature). No
  MongoDB sprint is used for training. All non-empty MongoDB sprints still open at the checkpoint are test sprints.
- Primary comparisons, four: pooled lead over the open count and over the open share at 25%, for serious spillover and
  serious rollover, 10,000 project resamples, Holm over the four.
- Reading: CONFIRMED if all four leads are positive and at least three intervals exclude zero; PARTLY if all four
  are positive and one or two exclude zero; otherwise NOT CONFIRMED.
- Secondary: the same at 50%; the count against the model for yes or no; within projects; and the two MariaDB projects
  with the export's resolution dates (their history could not be pulled), reported in the repository only.
- The result is reported in the paper whatever it is.

## Addendum 4 (29 Dec 2026, exploratory, fixed before the status history was pulled or either test was run)

A. Status check of the labels (`jr/status_label.py`). This is an automatic check on tracker data. It is NOT the hand
   check by two raters, which is still open.
- Issues: every issue committed to a scored test sprint of Red Hat, the third cohort and MongoDB. TAWOS is left out
  because only its export is at hand.
- The Status field is replayed to the planned end. The site's own status list says which names are of category "done".
  A status that is not "done" counts as HANDED OVER (work finished, waiting for others) if its name matches, in any case:
  review|verif|qa|qe|test|modified|release|merge|accept|approv|staged|deliver|fixed
- Reported: of the committed issues that our label calls unresolved, the share whose status at the planned end was
  done, handed over, other in progress, or not started (category "new").
- Two new labels: left over unless done (S1), left over unless done or handed over (S2). An issue resolved by the
  planned end is finished under both. Sprint labels use the same lines (above 0, and at least 30%).
- The predictions of the paper are NOT refitted. The same scores are scored again against S1 and S2: model against open
  count and open share at 25% for the serious label, and against the open count for the yes-or-no label.

B. Would a warning have helped? (`jr/warn_value.py`) A simulation on past sprints, not a trial with teams.
- At 25% of the sprint a team steps in when the estimated chance of serious spillover reaches t. Net benefit per 100
  sprints = right warnings minus wrong warnings times t/(1-t). t = 0.5, 0.6, 0.7, 0.8, 0.9.
- Policies: the model; the open count and the open share, each turned into a chance by a one-variable logistic
  regression fitted on the same training sprints as the model; warn on every sprint; never warn.
- TAWOS, Red Hat (own models), MongoDB (transferred model). 95% intervals from 10,000 project resamples, for the model
  against the best of the four other policies at each t and against each rule.
- Reported whatever it shows. It says nothing about whether a team that is warned can change the outcome.

## Addendum 5 (29 Dec 2026, exploratory, after review; fixed before running)

Organisations (`jr/org_level.py`). Same saved scores at 25%, serious spillover. (a) The two leads on TAWOS with its nine
organisations resampled instead of projects. (b) The two leads inside each of the 14 organisations that has at least
five sprints of each class, and in how many of them the model leads. Reported whatever it shows.

## Second confirmation on further organisations (29 Dec 2026, FIXED BEFORE ANY OF THESE SITES WAS SCREENED)

Why: the first confirmation rests on one organisation, and only one of its four leads survived a Holm adjustment.

- Candidate sites, listed before looking at any of them for this study: public Jira sites of organisations that are in none of the four
  cohorts and not in TAWOS: FOLIO, OpenLMIS, DHIS2, Ed-Fi, Northern.tech (Mender), OpenNMS, HPCC Systems, Crossref, O-RAN-SC,
  OpenMRS, Open edX, Sakai, Alfresco, Nuxeo, Qt, DAOS, OpenDaylight, Couchbase, Hibernate, Unicode. A site that cannot be reached, needs a login or
  has no sprints is noted and left out. No site is added after the first change log is pulled.
- Projects: the third-cohort rule unchanged (at least 300 sprint issues; at least 50 closed sprints of at most 60 days; at most 20% of
  them shared; number gap at most 0.68). At most FOUR projects per organisation, those with the most closed sprints, so
  that no organisation dominates. Projects and organisations that pass are all used.
- The resolution history is pulled together with the Sprint and Story Points history.
- Model: exactly the one of the first confirmation (`jr/confirm_transfer.py`: trained on TAWOS and Red Hat only). All non-empty sprints
  still open at 25% are test sprints. Nothing is trained on these projects.
- Primary, four comparisons: pooled lead over the open count and the open share at 25%, serious spillover and serious rollover,
  10,000 project resamples, Holm over the four.
- STRICTER success rule than before: CONFIRMED only if all four leads are positive and at least three have an adjusted p below 0.05;
  PARTLY if all four are positive and one or two are below 0.05; otherwise NOT CONFIRMED.
- Secondary: organisations resampled instead of projects; the lead inside each organisation; 50% of the sprint; the count against
  the model on yes or no; the warning simulation.
- The result is reported in the paper whatever it is, beside the first confirmation and not instead of it.

### Screen (29 Dec 2026, sprint counts only, before any outcome)
Closed sprints of at most 60 days (shared in brackets): OpenLMIS OLMIS 325 (0); DHIS2 DHIS2 183 (26), ANDROSDK 99, ANDROAPP 82, CLIM 17, LIBS 11 (9);
DAOS 62; Hibernate HSEARCH 156 (1), HBX 50, HHH 40; Ed-Fi DATASTD 57; Northern.tech MEN 289, CFE 180; OpenNMS NMS 390 (24), OPG 6 (4);
O-RAN-SC ODUHIGH 85, NONRTRIC 57, OAM 46; Qt QTBUG 738 (23), QDS 364 (6), QTIFW 127 (13), QTCREATORBUG 47; Couchbase CBL 196, CBG 89,
NCBC 153 (46), CXXCBC 51 (35); OpenMRS O3 42, OCLOMRS 41, RA 37; OpenDaylight TRNSPRTPCE 38; Unicode CLDR 1. FOLIO below.
Without a project of 300 sprint issues: HPCC Systems, Sakai, Alfresco, Crossref, Open edX (the last two show no sprints). Not reachable: Nuxeo.
FOLIO: only ERM passes (194 closed sprints, 2 shared); every other project has fewer than 50 or shares more than 20% (FAT 663 (530), CIRC 179 (154),
STCOM 151 (126), RANCHER 136 (41), FOLIO 134 (42), UIIN 129 (102), and smaller ones).
Number gaps: OLMIS .04, DHIS2 .10, ANDROAPP .09, ANDROSDK .05, DAOS .09, HBX .00, HSEARCH .01, DATASTD .11, CFE .09, MEN .55, NMS .19, NONRTRIC .01,
ODUHIGH .01, QDS .17, QTBUG .09, QTIFW .13. Couchbase CBG .90 and CBL .92 fail step 5.
Result: 17 projects of 10 organisations: OLMIS; DHIS2, ANDROSDK, ANDROAPP; DAOS; HSEARCH, HBX; DATASTD; MEN, CFE; NMS; ODUHIGH, NONRTRIC;
QTBUG, QDS, QTIFW; ERM. Note: Hibernate is sponsored by Red Hat, whose projects are in the training data; the result is also given without it.

## Addendum 6 (29 Dec 2026, exploratory, after review; fixed before running)

Other lines (`jr/other_lines.py`). The leads at 25% of the sprint with "serious" set at 20% and at 50% instead of 30%, main label: TAWOS and
Red Hat with their own models, the ten organisations with the transferred model. Same features, settings and test sprints. Reported whatever it shows.

## Addendum 7 (29 Dec 2026, exploratory, after review; fixed before running)

Two-number model under transfer (`jr/two_number_transfer.py`). Logistic regression on the open count and the open share only (settings of
`jr/simple_model.py`), and logistic regression on all features, both trained on TAWOS and Red Hat only, scored on the ten organisations and on MongoDB
at 25% of the sprint, for both serious labels, on the same sprints as the confirmation tests. Reported: AUC of each, the full boosting model's lead over
each (pooled, 10,000 project resamples; within projects), and the two-number model's lead over each single rule. If the full model has no
clear lead over the two-number model, the paper says that a two-number model is enough there.

## Addendum 8 (29 Dec 2026, exploratory, after review; fixed before running)

Which inputs carry the transfer (`jr/transfer_ablation.py`). The transferred model of the second confirmation is refitted without one input group at a
time (commitment, team record, issue features, progress) and with progress alone, and scored on the ten organisations at 25%, both serious
labels. Reported: AUC and the change against the full model with 95% project intervals (10,000 resamples), pooled and within projects.

## Addendum 9 (29 Dec 2026, after an outside review; written while the run was going, before its result was seen)

Rollover labels at the training cutoff (`jr/roll_times.py`, `jr/label_known.py`). The stricter label of a training sprint counted every later move of an
issue, also moves after the cutoff of the quarter, although the sprint was treated as known from its closure. This is a look-ahead in the training
labels of the stricter label only. The runs are repeated with training labels built from moves recorded before the cutoff. Test labels do not change.
The corrected numbers replace the published ones in the paper whatever they show, and the success rules of both confirmation tests are applied again.

## Addendum 10 (29 Dec 2026, after the same review; fixed before running)

Ten organisations, 25% of the sprint (`jr/review_checks.py`): (a) the two-number model against the full transferred model on calibration, simulated net
benefit at the five lines and the safest fifth, main label; (b) the leads over both rules with every project given the same weight, organisations resampled, and each
organisation left out in turn, both serious labels. Reported whatever they show.

Result of addendum 9: at most 0.44% of training labels change; largest change of a lead 0.006; MongoDB passes its own rule and one of four leads is significant after Holm, as before; the ten
organisations pass the stricter rule with four of four, as before. Result of addendum 10: the full model has a higher net benefit than the two-number model at all five lines on the main label, clear at 0.7, 0.8
and 0.9; all leads over the two rules stay clear with organisations resampled, with any organisation left out and with equal project weights.

## Addendum 11 (29 Dec 2026, exploratory, after a second outside review; fixed before running)

Same follow-up window for training and test (`jr/fixed_window.py`). An unresolved issue counts as rolled over only if it was put into another sprint by 30 days after its own sprint closed, in training
and in test. A training sprint is eligible only once those 30 days have passed before the cutoff; a test sprint only if its 30 days end before the last recorded move of its cohort. Serious line 30%, 25% of the
sprint, TAWOS and Red Hat with their own models, MongoDB and the ten organisations with the transferred model. Reported whatever it shows, next to the leads without a window.

Result of addendum 11: ten organisations 0.120 and 0.124, both clear; MongoDB 0.031 (not clear) and 0.148 (clear), as without the window; TAWOS 0.057 and 0.185, Red Hat 0.177 and 0.213, all clear.
