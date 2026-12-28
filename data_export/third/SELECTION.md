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
