# Leakage audit, full table

T: TAWOS. R: Red Hat. Gains are AUC differences with 95% project intervals.

| Mechanism | How often | Effect |
|---|---|---|
| Empty sprints kept as negatives | 35% of T sprints and 8% of R sprints commit nothing | Pooled spillover AUC of Strict+4 rises by 0.117 on T with no added skill |
| Issues closed without a resolution date | 56% to 69% of sprint issues in three T projects, at most 6% elsewhere | With the three projects, 30% of non-empty T sprints seem to resolve none of their committed issues; without them, 25% |
| History from a sprint whose outcome is not yet known | 57% of T sprints start before the previous sprint's outcome is known | Avoided by construction; the strict set admits only finished sprints |
| Resolution read from the export, not replayed | 3.1% of T issue-sprint pairs misjudged at the planned end; committed count differs in 4.5% (T) and 4.7% (R) of sprints | The serious-spillover gain of the four features on T loses its clear interval: +0.028 [-0.010, 0.071] against +0.041 [0.020, 0.078] with the replay |
| Training on later sprints of other projects (the usual per-project split, not our protocol) | 87% (T) and 66% (R) of test sprints would be affected | Little: Strict+4 AUC moves by at most 0.007 when such sprints are removed |
| Fallback to exported values | In 45% (T) and 38% (R) of test sprints no committed issue needs a fallback | Pooled values. Scored on those sprints, the serious-spillover gain of the four features holds on R (+0.067 [0.044, 0.164]) and is unclear on T (+0.031 [-0.005, 0.065]). Refitted on such sprints alone, it is clear in both: +0.040 [0.009, 0.073] (T) and +0.054 [0.030, 0.119] (R) |

# The twelve planned comparisons per source

Pooled ROC-AUC difference, 95% project interval, Holm-adjusted p over the twelve of each source, and the within-project difference (unadjusted).
ctx+worki: planning context plus burndown-shape indicators. choet: iteration counts of earlier work.

| Source | Stage | Outcome | At | Comparison | Difference | Holm p | Within projects |
|---|---|---|---|---|---|---|---|
| TAWOS | planning | spillover | start | strict+new - strict | +0.019 [0.006, 0.034] | 0.027 | +0.027 [0.013, 0.044] |
| TAWOS | planning | serious_spillover | start | strict+new - strict | +0.041 [0.020, 0.078] | 0.001 | +0.052 [0.034, 0.086] |
| TAWOS | insprint | spillover | 25% | ours - ctx+worki | +0.039 [0.016, 0.060] | 0.010 | +0.049 [0.016, 0.096] |
| TAWOS | insprint | spillover | 50% | ours - ctx+worki | +0.057 [0.029, 0.088] | 0.001 | +0.068 [0.028, 0.121] |
| TAWOS | insprint | serious_spillover | 25% | ours - ctx+worki | +0.037 [0.012, 0.071] | 0.027 | +0.060 [0.028, 0.104] |
| TAWOS | insprint | serious_spillover | 50% | ours - ctx+worki | +0.063 [0.043, 0.088] | 0.001 | +0.085 [0.049, 0.134] |
| TAWOS | insprint | spillover | 25% | ours - choet | +0.054 [0.015, 0.102] | 0.027 | +0.044 [-0.005, 0.113] |
| TAWOS | insprint | spillover | 50% | ours - choet | +0.032 [0.003, 0.070] | 0.055 | +0.029 [-0.011, 0.087] |
| TAWOS | insprint | serious_spillover | 25% | ours - choet | +0.065 [0.021, 0.130] | 0.027 | +0.038 [-0.011, 0.123] |
| TAWOS | insprint | serious_spillover | 50% | ours - choet | +0.056 [0.012, 0.126] | 0.027 | +0.052 [-0.006, 0.145] |
| TAWOS | planning | spillover | start | strict+new - scope | +0.024 [-0.011, 0.065] | 0.166 | +0.010 [-0.022, 0.061] |
| TAWOS | planning | serious_spillover | start | strict+new - scope | +0.127 [0.059, 0.184] | 0.004 | +0.056 [-0.018, 0.130] |
| Red Hat | planning | spillover | start | strict+new - strict | +0.013 [-0.003, 0.023] | 0.877 | +0.022 [-0.010, 0.031] |
| Red Hat | planning | serious_spillover | start | strict+new - strict | +0.083 [0.057, 0.143] | 0.001 | +0.085 [0.034, 0.125] |
| Red Hat | insprint | spillover | 25% | ours - ctx+worki | +0.001 [-0.005, 0.012] | 1.000 | -0.005 [-0.009, 0.021] |
| Red Hat | insprint | spillover | 50% | ours - ctx+worki | -0.001 [-0.007, 0.010] | 1.000 | -0.002 [-0.008, 0.019] |
| Red Hat | insprint | serious_spillover | 25% | ours - ctx+worki | +0.006 [-0.005, 0.018] | 1.000 | -0.003 [-0.013, 0.021] |
| Red Hat | insprint | serious_spillover | 50% | ours - ctx+worki | +0.010 [-0.001, 0.023] | 0.531 | +0.002 [-0.007, 0.031] |
| Red Hat | insprint | spillover | 25% | ours - choet | +0.010 [-0.017, 0.029] | 1.000 | +0.005 [-0.027, 0.010] |
| Red Hat | insprint | spillover | 50% | ours - choet | +0.015 [-0.006, 0.034] | 0.877 | +0.010 [-0.020, 0.061] |
| Red Hat | insprint | serious_spillover | 25% | ours - choet | +0.086 [0.063, 0.115] | 0.001 | +0.087 [0.042, 0.107] |
| Red Hat | insprint | serious_spillover | 50% | ours - choet | +0.064 [0.037, 0.091] | 0.001 | +0.075 [0.052, 0.090] |
| Red Hat | planning | spillover | start | strict+new - scope | +0.021 [0.003, 0.037] | 0.241 | +0.017 [-0.019, 0.036] |
| Red Hat | planning | serious_spillover | start | strict+new - scope | +0.085 [0.054, 0.130] | 0.001 | +0.087 [0.025, 0.117] |
| Third | planning | spillover | start | strict+new - strict | +0.029 [-0.011, 0.080] | 0.922 | +0.054 [-0.031, 0.094] |
| Third | planning | serious_spillover | start | strict+new - strict | +0.019 [0.004, 0.079] | 0.198 | +0.041 [-0.002, 0.130] |
| Third | insprint | spillover | 25% | ours - ctx+worki | +0.038 [-0.007, 0.071] | 0.922 | +0.062 [-0.005, 0.085] |
| Third | insprint | spillover | 50% | ours - ctx+worki | +0.063 [0.012, 0.096] | 0.006 | +0.093 [0.025, 0.096] |
| Third | insprint | serious_spillover | 25% | ours - ctx+worki | +0.012 [-0.006, 0.078] | 0.922 | +0.018 [0.016, 0.060] |
| Third | insprint | serious_spillover | 50% | ours - ctx+worki | +0.019 [0.006, 0.041] | 0.120 | +0.042 [0.013, 0.054] |
| Third | insprint | spillover | 25% | ours - choet | +0.049 [0.001, 0.082] | 0.296 | +0.078 [-0.017, 0.083] |
| Third | insprint | spillover | 50% | ours - choet | +0.041 [0.010, 0.053] | 0.037 | +0.052 [-0.018, 0.056] |
| Third | insprint | serious_spillover | 25% | ours - choet | +0.069 [0.026, 0.149] | 0.023 | +0.064 [0.010, 0.067] |
| Third | insprint | serious_spillover | 50% | ours - choet | +0.028 [-0.034, 0.079] | 0.922 | +0.035 [-0.066, 0.043] |
| Third | planning | spillover | start | strict+new - scope | +0.009 [-0.045, 0.038] | 1.000 | -0.006 [-0.076, 0.012] |
| Third | planning | serious_spillover | start | strict+new - scope | +0.029 [-0.074, 0.129] | 1.000 | -0.021 [-0.097, 0.112] |

The third cohort was not part of the plan for these twelve; its rows are given for completeness.

## Transfer test, MongoDB (primary) and MariaDB (secondary)

Model trained on TAWOS and Red Hat only. Pooled ROC-AUC lead of the model over each board rule, 95% project interval. MongoDB: eight projects. MariaDB has two projects, so its interval and p-value have no inferential value; it was named as a secondary check in `data_export/third/SELECTION.md` and is listed for completeness. Only 3 of its 350 sprints end with nothing left over.

### MongoDB

| Outcome | At | Rule | n | Model | Rule AUC | Lead | Within projects | Holm p (four primary) |
|---|---|---|---|---|---|---|---|---|
| serious_spillover | 25% | open count | 469 | 0.765 | 0.715 | +0.049 [0.001, 0.140] | +0.114 | 0.119 |
| serious_spillover | 25% | open share | 469 | 0.765 | 0.652 | +0.112 [0.032, 0.157] | +0.063 | 0.042 |
| serious_spillover | 50% | open count | 468 | 0.808 | 0.758 | +0.050 [0.007, 0.115] | +0.116 |  |
| serious_spillover | 50% | open share | 468 | 0.808 | 0.761 | +0.047 [-0.026, 0.105] | +0.016 |  |
| serious_rollover | 25% | open count | 469 | 0.737 | 0.714 | +0.023 [-0.034, 0.119] | +0.029 | 0.495 |
| serious_rollover | 25% | open share | 469 | 0.737 | 0.596 | +0.141 [0.006, 0.169] | +0.087 | 0.119 |
| serious_rollover | 50% | open count | 468 | 0.770 | 0.746 | +0.025 [-0.008, 0.104] | +0.026 |  |
| serious_rollover | 50% | open share | 468 | 0.770 | 0.678 | +0.093 [0.008, 0.128] | +0.033 |  |
| spillover | 25% | open count | 469 | 0.957 | 0.951 | +0.006 [-0.022, 0.041] | +0.000 |  |
| spillover | 25% | open share | 469 | 0.957 | 0.581 | +0.375 [0.215, 0.487] | +0.291 |  |
| spillover | 50% | open count | 468 | 0.961 | 0.964 | -0.003 [-0.037, 0.022] | -0.021 |  |
| spillover | 50% | open share | 468 | 0.961 | 0.684 | +0.276 [0.107, 0.421] | +0.254 |  |
| rollover | 25% | open count | 469 | 0.904 | 0.909 | -0.006 [-0.038, 0.018] | -0.029 |  |
| rollover | 25% | open share | 469 | 0.904 | 0.526 | +0.378 [0.162, 0.482] | +0.409 |  |
| rollover | 50% | open count | 468 | 0.917 | 0.916 | +0.001 [-0.024, 0.012] | -0.004 |  |
| rollover | 50% | open share | 468 | 0.917 | 0.581 | +0.337 [0.122, 0.473] | +0.470 |  |

### MariaDB

| Outcome | At | Rule | n | Model | Rule AUC | Lead | Within projects | Holm p (four primary) |
|---|---|---|---|---|---|---|---|---|
| serious_spillover | 25% | open count | 350 | 0.744 | 0.650 | +0.093 | +0.084 |  |
| serious_spillover | 25% | open share | 350 | 0.744 | 0.683 | +0.061 | +0.026 |  |
| serious_spillover | 50% | open count | 350 | 0.783 | 0.692 | +0.091 | +0.100 |  |
| serious_spillover | 50% | open share | 350 | 0.783 | 0.727 | +0.056 | +0.036 |  |
| serious_rollover | 25% | open count | 350 | 0.727 | 0.710 | +0.017 | +0.032 |  |
| serious_rollover | 25% | open share | 350 | 0.727 | 0.638 | +0.089 | +0.058 |  |
| serious_rollover | 50% | open count | 350 | 0.725 | 0.733 | -0.009 | -0.002 |  |
| serious_rollover | 50% | open share | 350 | 0.725 | 0.654 | +0.071 | +0.037 |  |
| spillover | 25% | open count | 350 | 0.977 | 0.966 | +0.011 | +0.008 |  |
| spillover | 25% | open share | 350 | 0.977 | 0.822 | +0.155 | +0.201 |  |
| spillover | 50% | open count | 350 | 0.989 | 0.981 | +0.007 | +0.002 |  |
| spillover | 50% | open share | 350 | 0.989 | 0.872 | +0.116 | +0.142 |  |
| rollover | 25% | open count | 350 | 0.853 | 0.886 | -0.034 | -0.033 |  |
| rollover | 25% | open share | 350 | 0.853 | 0.402 | +0.450 | +0.385 |  |
| rollover | 50% | open count | 350 | 0.893 | 0.948 | -0.055 | -0.057 |  |
| rollover | 50% | open share | 350 | 0.893 | 0.492 | +0.400 | +0.323 |  |

## Hidden issues, MongoDB

Counted on jira.mongodb.org on 29 Dec 2026 with the definition of `jr/visibility.py` (first issue number that entered a sprint to the highest number). File: `results/mongodb_clean/visibility_gaps.csv`. Median 17%, range 9% to 34%.

## Status check of the labels and warning simulation (addendum 4, 29 Dec 2026)

Automatic check on workflow status, not a hand check. Share of issue-sprint cases by status at the planned end (`results/status_label.csv`). In MongoDB 15% of the resolved cases carry a status name the site no longer lists, almost all resolved ones; they do not enter the comparison.

| cohort        | ours        |     n |   in progress |   not started |   handed over |   done |   missing |   unknown name |
|:--------------|:------------|------:|--------------:|--------------:|--------------:|-------:|----------:|---------------:|
| redhat_clean  | unresolved  | 16882 |         0.43  |         0.309 |         0.244 |  0.017 |     0.001 |          0     |
| redhat_clean  | rolled over | 13213 |         0.455 |         0.292 |         0.25  |  0.004 |     0     |          0     |
| redhat_clean  | resolved    | 10390 |         0     |         0     |         0.003 |  0.997 |     0     |          0     |
| other_clean   | unresolved  |  1633 |         0.281 |         0.433 |         0.278 |  0.008 |     0     |          0     |
| other_clean   | rolled over |  1280 |         0.298 |         0.418 |         0.284 |  0     |     0     |          0     |
| other_clean   | resolved    |  1544 |         0.003 |         0.001 |         0     |  0.996 |     0     |          0     |
| mongodb_clean | unresolved  |  3838 |         0.354 |         0.467 |         0.178 |  0     |     0     |          0.001 |
| mongodb_clean | rolled over |  3406 |         0.372 |         0.448 |         0.18  |  0     |     0     |          0.001 |
| mongodb_clean | resolved    |  3942 |         0     |         0     |         0     |  0.845 |     0     |          0.154 |

Same scores at 25% against the labels of the paper (S0), done as finished (S1), done or handed over as finished (S2):

| cohort        | outcome           | label   |    n |   rate |   same_as_paper |   model |   open_count |   d_open_count |   lo_open_count |   hi_open_count |   open_share |   d_open_share |   lo_open_share |   hi_open_share |
|:--------------|:------------------|:--------|-----:|-------:|----------------:|--------:|-------------:|---------------:|----------------:|----------------:|-------------:|---------------:|----------------:|----------------:|
| redhat_clean  | serious_spillover | S0      | 1530 |  0.86  |           1     |   0.801 |        0.653 |          0.148 |           0.1   |           0.234 |        0.656 |          0.145 |           0.041 |           0.205 |
| redhat_clean  | serious_spillover | S1      | 1530 |  0.858 |           0.997 |   0.799 |        0.652 |          0.147 |           0.099 |           0.233 |        0.654 |          0.145 |           0.042 |           0.204 |
| redhat_clean  | serious_spillover | S2      | 1530 |  0.719 |           0.859 |   0.638 |        0.521 |          0.118 |           0.052 |           0.218 |        0.63  |          0.008 |          -0.086 |           0.111 |
| redhat_clean  | spillover         | S0      | 1530 |  0.957 |           1     |   0.925 |        0.915 |          0.01  |          -0.028 |           0.032 |        0.508 |          0.417 |           0.226 |           0.542 |
| redhat_clean  | spillover         | S1      | 1530 |  0.956 |           0.999 |   0.925 |        0.915 |          0.01  |          -0.028 |           0.032 |        0.514 |          0.411 |           0.226 |           0.541 |
| redhat_clean  | spillover         | S2      | 1530 |  0.926 |           0.969 |   0.819 |        0.839 |         -0.02  |          -0.088 |           0.015 |        0.456 |          0.363 |           0.243 |           0.49  |
| other_clean   | serious_spillover | S0      |  253 |  0.672 |           1     |   0.857 |        0.807 |          0.051 |          -0.018 |           0.095 |        0.756 |          0.101 |          -0.002 |           0.245 |
| other_clean   | serious_spillover | S1      |  253 |  0.664 |           0.992 |   0.851 |        0.797 |          0.054 |          -0.018 |           0.096 |        0.75  |          0.101 |           0.01  |           0.245 |
| other_clean   | serious_spillover | S2      |  253 |  0.549 |           0.878 |   0.762 |        0.7   |          0.062 |          -0.016 |           0.103 |        0.712 |          0.05  |          -0.069 |           0.162 |
| other_clean   | spillover         | S0      |  253 |  0.759 |           1     |   0.921 |        0.927 |         -0.006 |          -0.045 |           0.012 |        0.742 |          0.18  |           0.059 |           0.296 |
| other_clean   | spillover         | S1      |  253 |  0.759 |           1     |   0.921 |        0.927 |         -0.006 |          -0.045 |           0.012 |        0.742 |          0.18  |           0.059 |           0.296 |
| other_clean   | spillover         | S2      |  253 |  0.704 |           0.945 |   0.89  |        0.897 |         -0.007 |          -0.039 |           0.012 |        0.7   |          0.19  |           0.097 |           0.315 |
| mongodb_clean | serious_spillover | S0      |  469 |  0.795 |           1     |   0.765 |        0.715 |          0.049 |           0.001 |           0.14  |        0.652 |          0.112 |           0.032 |           0.157 |
| mongodb_clean | serious_spillover | S1      |  469 |  0.795 |           1     |   0.765 |        0.715 |          0.049 |           0.001 |           0.14  |        0.652 |          0.112 |           0.032 |           0.157 |
| mongodb_clean | serious_spillover | S2      |  469 |  0.689 |           0.893 |   0.734 |        0.632 |          0.102 |           0.066 |           0.176 |        0.678 |          0.057 |           0.001 |           0.105 |
| mongodb_clean | spillover         | S0      |  469 |  0.921 |           1     |   0.957 |        0.951 |          0.006 |          -0.022 |           0.041 |        0.581 |          0.375 |           0.215 |           0.487 |
| mongodb_clean | spillover         | S1      |  469 |  0.921 |           1     |   0.957 |        0.951 |          0.006 |          -0.022 |           0.041 |        0.581 |          0.375 |           0.215 |           0.487 |
| mongodb_clean | spillover         | S2      |  469 |  0.902 |           0.981 |   0.944 |        0.939 |          0.004 |          -0.015 |           0.031 |        0.554 |          0.389 |           0.207 |           0.51  |

Net benefit per 100 sprints (`results/warn_value.csv`):

| cohort          |   t |    n |   base |   model_warns |   wrong_warnings |   missed |   nb_model |   nb_open count |   nb_open share |   nb_always |   nb_never | best_other   |   d_open count |   lo_open count |   hi_open count |   d_best |   lo_best |   hi_best |   d_open share |   lo_open share |   hi_open share |   d_always |   lo_always |   hi_always |
|:----------------|----:|-----:|-------:|--------------:|-----------------:|---------:|-----------:|----------------:|----------------:|------------:|-----------:|:-------------|---------------:|----------------:|----------------:|---------:|----------:|----------:|---------------:|----------------:|----------------:|-----------:|------------:|------------:|
| tawos_all_clean | 0.5 |  726 |   0.83 |          0.9  |               73 |       22 |      70.11 |           66.39 |           68.6  |       66.39 |          0 | open share   |           3.72 |            1.58 |            6.38 |     1.52 |      0.14 |      3.34 |           1.52 |            0.14 |            3.34 |       3.72 |        1.58 |        6.38 |
| tawos_all_clean | 0.6 |  726 |   0.83 |          0.86 |               61 |       38 |      65.36 |           58.33 |           62.6  |       57.99 |          0 | open share   |           7.02 |            3.07 |           12.2  |     2.76 |      0.67 |      5.18 |           2.76 |            0.67 |            5.18 |       7.37 |        3.34 |       12.71 |
| tawos_all_clean | 0.7 |  726 |   0.83 |          0.79 |               43 |       72 |      59.46 |           40.96 |           53.54 |       43.98 |          0 | open share   |          18.5  |           12.73 |           24.97 |     5.92 |      2.65 |     10.91 |           5.92 |            2.65 |           10.91 |      15.47 |        7.33 |       26.96 |
| tawos_all_clean | 0.8 |  726 |   0.83 |          0.69 |               29 |      130 |      49.31 |           16.25 |           37.6  |       15.98 |          0 | open share   |          33.06 |           17.66 |           49.79 |    11.71 |      5.29 |     20.3  |          11.71 |            5.29 |           20.3  |      33.33 |       16.24 |       56.62 |
| tawos_all_clean | 0.9 |  726 |   0.83 |          0.53 |               17 |      237 |      29.48 |            7.44 |            0    |      -68.04 |          0 | open count   |          22.04 |            5.53 |           38.99 |    22.04 |      5.53 |     38.99 |          29.48 |            4.71 |           48.66 |      97.52 |       47.9  |      164.71 |
| redhat_clean    | 0.5 | 1530 |   0.86 |          0.96 |              176 |       27 |      72.74 |           72.03 |           72.61 |       72.03 |          0 | open share   |           0.72 |           -0.57 |            1.53 |     0.13 |     -1    |      0.84 |           0.13 |           -1    |            0.84 |       0.72 |       -0.57 |        1.53 |
| redhat_clean    | 0.6 | 1530 |   0.86 |          0.93 |              156 |       44 |      67.84 |           65.03 |           66.4  |       65.03 |          0 | open share   |           2.81 |            0.4  |            4.76 |     1.44 |     -0.38 |      2.93 |           1.44 |           -0.38 |            2.93 |       2.81 |        0.4  |        4.76 |
| redhat_clean    | 0.7 | 1530 |   0.86 |          0.89 |              138 |       89 |      59.15 |           53.38 |           56.75 |       53.38 |          0 | open share   |           5.77 |            0.46 |           10.43 |     2.4  |     -0.78 |      5.72 |           2.4  |           -0.78 |            5.72 |       5.77 |        0.46 |       10.43 |
| redhat_clean    | 0.8 | 1530 |   0.86 |          0.82 |              104 |      158 |      48.5  |           30.06 |           39.87 |       30.06 |          0 | open share   |          18.43 |            4.54 |           30.58 |     8.63 |     -1.32 |     18.78 |           8.63 |           -1.32 |           18.78 |      18.43 |        4.54 |       30.58 |
| redhat_clean    | 0.9 | 1530 |   0.86 |          0.68 |               58 |      332 |      30.2  |            2.68 |            6.28 |      -39.87 |          0 | open share   |          27.52 |           16.82 |           38.3  |    23.92 |      3.55 |     44.53 |          23.92 |            3.55 |           44.53 |      70.06 |       29.12 |      107.02 |
| mongodb_clean   | 0.5 |  469 |   0.8  |          0.89 |               67 |       22 |      60.55 |           59.06 |           63.33 |       59.06 |          0 | open share   |           1.49 |           -1.53 |           10.71 |    -2.77 |     -5.26 |     -0.26 |          -2.77 |           -5.26 |           -0.26 |       1.49 |       -1.53 |       10.71 |
| mongodb_clean   | 0.6 |  469 |   0.8  |          0.81 |               53 |       47 |      52.56 |           48.29 |           54.58 |       48.83 |          0 | open share   |           4.26 |           -4.21 |           26.34 |    -2.03 |     -8.33 |      8.81 |          -2.03 |           -8.33 |            8.81 |       3.73 |       -4.76 |       25.54 |
| mongodb_clean   | 0.7 |  469 |   0.8  |          0.71 |               41 |       79 |      42.29 |           32.91 |           37.67 |       31.77 |          0 | open share   |           9.38 |           -5.98 |           47.75 |     4.62 |     -3.5  |     19.01 |           4.62 |           -3.5  |           19.01 |      10.52 |       -5.18 |       51.48 |
| mongodb_clean   | 0.8 |  469 |   0.8  |          0.55 |               23 |      139 |      30.28 |           30.92 |           17.27 |       -2.35 |          0 | open count   |          -0.64 |           -6.3  |           10.22 |    -0.64 |     -6.3  |     10.22 |          13.01 |            4.91 |           35.96 |      32.62 |        4.72 |      118.08 |
| mongodb_clean   | 0.9 |  469 |   0.8  |          0.33 |               10 |      227 |      11.94 |            4.48 |           -9.17 |     -104.69 |          0 | open count   |           7.46 |          -16.83 |           24.32 |     7.46 |    -16.83 |     24.32 |          21.11 |           -1.04 |           38.3  |     116.63 |       52.45 |      322.28 |

## Early lead by organisation (addendum 5)

| org          | cohort          |   projects |    n |   not_serious |   d_open_count |   d_open_share |
|:-------------|:----------------|-----------:|-----:|--------------:|---------------:|---------------:|
| Apache       | tawos_all_clean |          2 |   51 |             7 |         -0.109 |         -0.131 |
| Appcelerator | tawos_all_clean |          6 |  193 |            15 |          0.053 |          0.125 |
| Atlassian    | tawos_all_clean |          6 |  150 |            21 |          0.079 |          0.312 |
| Hyperledger  | tawos_all_clean |          4 |   75 |            16 |          0.1   |          0.147 |
| LSST         | tawos_all_clean |          1 |   91 |             6 |         -0.043 |          0.097 |
| Moodle       | tawos_all_clean |          1 |   17 |             2 |        nan     |        nan     |
| MuleSoft     | tawos_all_clean |          2 |   94 |            33 |          0.189 |          0.02  |
| Sonatype     | tawos_all_clean |          1 |   30 |            16 |          0.295 |          0.112 |
| Spring       | tawos_all_clean |          2 |   25 |             6 |          0.057 |          0.009 |
| Red Hat      | redhat_clean    |         17 | 1530 |           214 |          0.148 |          0.145 |
| ONAP         | other_clean     |          4 |   89 |            29 |          0.036 |          0.152 |
| Percona      | other_clean     |          2 |   43 |             5 |         -0.061 |          0.168 |
| SonarSource  | other_clean     |          1 |  121 |            49 |          0.112 |          0.055 |
| MongoDB      | mongodb_clean   |          8 |  469 |            96 |          0.049 |          0.112 |

## Second confirmation: 17 projects, ten organisations

Model trained on TAWOS and Red Hat only (`results/confirm2_clean/confirm_transfer.csv`).

| outcome           |   checkpoint | rule       | primary   |    n |   n_all |   positives |   model_auc |   rule_auc |   lead |     lo |    hi |     p |   within_lead |   w_lo |   w_hi |   projects |   p_holm |
|:------------------|-------------:|:-----------|:----------|-----:|--------:|------------:|------------:|-----------:|-------:|-------:|------:|------:|--------------:|-------:|-------:|-----------:|---------:|
| serious_spillover |         0.25 | open count | True      | 3107 |    3107 |        2599 |       0.822 |      0.685 |  0.137 |  0.095 | 0.175 | 0     |         0.082 |  0.056 |  0.121 |         17 |        0 |
| serious_spillover |         0.25 | open share | True      | 3107 |    3107 |        2599 |       0.822 |      0.691 |  0.131 |  0.052 | 0.182 | 0     |         0.063 |  0.001 |  0.147 |         17 |        0 |
| serious_spillover |         0.5  | open count | False     | 3094 |    3094 |        2590 |       0.867 |      0.734 |  0.134 |  0.09  | 0.177 | 0     |         0.106 |  0.061 |  0.156 |         17 |      nan |
| serious_spillover |         0.5  | open share | False     | 3094 |    3094 |        2590 |       0.867 |      0.798 |  0.07  |  0.014 | 0.106 | 0.008 |         0.028 | -0     |  0.061 |         17 |      nan |
| serious_rollover  |         0.25 | open count | True      | 3107 |    3107 |        2325 |       0.759 |      0.636 |  0.122 |  0.08  | 0.16  | 0     |         0.096 |  0.057 |  0.131 |         17 |        0 |
| serious_rollover  |         0.25 | open share | True      | 3107 |    3107 |        2325 |       0.759 |      0.632 |  0.127 |  0.058 | 0.178 | 0     |         0.106 |  0.016 |  0.185 |         17 |        0 |
| serious_rollover  |         0.5  | open count | False     | 3094 |    3094 |        2317 |       0.794 |      0.671 |  0.123 |  0.084 | 0.166 | 0     |         0.104 |  0.072 |  0.136 |         17 |      nan |
| serious_rollover  |         0.5  | open share | False     | 3094 |    3094 |        2317 |       0.794 |      0.703 |  0.091 |  0.035 | 0.14  | 0     |         0.082 |  0.015 |  0.141 |         17 |      nan |
| spillover         |         0.25 | open count | False     | 3107 |    3107 |        2966 |       0.913 |      0.911 |  0.002 | -0.014 | 0.014 | 0.926 |        -0.017 | -0.029 | -0.002 |         16 |      nan |
| spillover         |         0.25 | open share | False     | 3107 |    3107 |        2966 |       0.913 |      0.576 |  0.337 |  0.261 | 0.404 | 0     |         0.354 |  0.258 |  0.492 |         16 |      nan |
| spillover         |         0.5  | open count | False     | 3094 |    3094 |        2955 |       0.934 |      0.931 |  0.003 | -0.014 | 0.019 | 0.802 |        -0.017 | -0.034 |  0.01  |         16 |      nan |
| spillover         |         0.5  | open share | False     | 3094 |    3094 |        2955 |       0.934 |      0.719 |  0.215 |  0.134 | 0.286 | 0     |         0.211 |  0.14  |  0.278 |         16 |      nan |
| rollover          |         0.25 | open count | False     | 3107 |    3107 |        2868 |       0.846 |      0.833 |  0.012 | -0.004 | 0.026 | 0.122 |         0.007 | -0.007 |  0.021 |         17 |      nan |
| rollover          |         0.25 | open share | False     | 3107 |    3107 |        2868 |       0.846 |      0.511 |  0.335 |  0.276 | 0.386 | 0     |         0.34  |  0.289 |  0.407 |         17 |      nan |
| rollover          |         0.5  | open count | False     | 3094 |    3094 |        2858 |       0.857 |      0.845 |  0.012 | -0.005 | 0.029 | 0.164 |         0.005 | -0.017 |  0.023 |         17 |      nan |
| rollover          |         0.5  | open share | False     | 3094 |    3094 |        2858 |       0.857 |      0.591 |  0.266 |  0.2   | 0.332 | 0     |         0.262 |  0.211 |  0.33  |         17 |      nan |

## Other lines for serious spillover (addendum 6)

| cohort          | label                      |   rate |    n | rule       |   model |   lead |     lo |    hi |   within |
|:----------------|:---------------------------|-------:|-----:|:-----------|--------:|-------:|-------:|------:|---------:|
| tawos_all_clean | label_serious_spillover_20 |  0.871 |  726 | open count |   0.884 |  0.101 |  0.059 | 0.152 |    0.03  |
| tawos_all_clean | label_serious_spillover_20 |  0.871 |  726 | open share |   0.884 |  0.192 |  0.12  | 0.267 |    0.114 |
| tawos_all_clean | label_serious_spillover    |  0.832 |  726 | open count |   0.843 |  0.153 |  0.071 | 0.228 |    0.077 |
| tawos_all_clean | label_serious_spillover    |  0.832 |  726 | open share |   0.843 |  0.151 |  0.076 | 0.235 |    0.062 |
| tawos_all_clean | label_serious_spillover_50 |  0.752 |  726 | open count |   0.828 |  0.238 |  0.129 | 0.343 |    0.16  |
| tawos_all_clean | label_serious_spillover_50 |  0.752 |  726 | open share |   0.828 |  0.099 |  0.052 | 0.144 |    0.028 |
| redhat_clean    | label_serious_spillover_20 |  0.925 | 1530 | open count |   0.833 |  0.082 | -0.008 | 0.137 |    0.124 |
| redhat_clean    | label_serious_spillover_20 |  0.925 | 1530 | open share |   0.833 |  0.228 |  0.063 | 0.303 |    0.21  |
| redhat_clean    | label_serious_spillover    |  0.86  | 1530 | open count |   0.801 |  0.148 |  0.1   | 0.234 |    0.142 |
| redhat_clean    | label_serious_spillover    |  0.86  | 1530 | open share |   0.801 |  0.145 |  0.041 | 0.205 |    0.133 |
| redhat_clean    | label_serious_spillover_50 |  0.688 | 1530 | open count |   0.798 |  0.246 |  0.19  | 0.34  |    0.222 |
| redhat_clean    | label_serious_spillover_50 |  0.688 | 1530 | open share |   0.798 |  0.129 |  0.073 | 0.17  |    0.111 |
| confirm2_clean  | label_serious_spillover_20 |  0.913 | 3107 | open count |   0.83  |  0.082 |  0.039 | 0.124 |    0.037 |
| confirm2_clean  | label_serious_spillover_20 |  0.913 | 3107 | open share |   0.83  |  0.174 |  0.09  | 0.248 |    0.14  |
| confirm2_clean  | label_serious_spillover    |  0.836 | 3107 | open count |   0.822 |  0.137 |  0.095 | 0.175 |    0.082 |
| confirm2_clean  | label_serious_spillover    |  0.836 | 3107 | open share |   0.822 |  0.131 |  0.052 | 0.182 |    0.063 |
| confirm2_clean  | label_serious_spillover_50 |  0.68  | 3107 | open count |   0.836 |  0.215 |  0.168 | 0.267 |    0.19  |
| confirm2_clean  | label_serious_spillover_50 |  0.68  | 3107 | open share |   0.836 |  0.117 |  0.052 | 0.158 |    0.06  |

## Two-number model on unseen organisations (addendum 7)

Trained on TAWOS and Red Hat only, 25% of the sprint. GB: full model. LR-2: open count and open share. LR-full: logistic regression on all features.

| cohort         | outcome           |    n | a    | b          |   auc_a |   auc_b |   lead |     lo |    hi |   within |   w_lo |   w_hi |
|:---------------|:------------------|-----:|:-----|:-----------|--------:|--------:|-------:|-------:|------:|---------:|-------:|-------:|
| confirm2_clean | serious_spillover | 3107 | GB   | LR-2       |   0.822 |   0.772 |  0.05  |  0.003 | 0.081 |    0.01  | -0.014 |  0.03  |
| confirm2_clean | serious_spillover | 3107 | GB   | LR-full    |   0.822 |   0.825 | -0.003 | -0.013 | 0.006 |   -0.006 | -0.018 |  0.005 |
| confirm2_clean | serious_spillover | 3107 | LR-2 | open count |   0.772 |   0.685 |  0.087 |  0.048 | 0.134 |    0.072 |  0.045 |  0.109 |
| confirm2_clean | serious_spillover | 3107 | LR-2 | open share |   0.772 |   0.691 |  0.081 |  0.024 | 0.126 |    0.053 | -0.012 |  0.132 |
| confirm2_clean | serious_rollover  | 3107 | GB   | LR-2       |   0.759 |   0.709 |  0.05  |  0.017 | 0.078 |    0.037 | -0.006 |  0.073 |
| confirm2_clean | serious_rollover  | 3107 | GB   | LR-full    |   0.759 |   0.749 |  0.01  | -0.009 | 0.028 |    0.02  | -0.006 |  0.038 |
| confirm2_clean | serious_rollover  | 3107 | LR-2 | open count |   0.709 |   0.636 |  0.073 |  0.045 | 0.101 |    0.059 |  0.043 |  0.085 |
| confirm2_clean | serious_rollover  | 3107 | LR-2 | open share |   0.709 |   0.632 |  0.077 |  0.012 | 0.12  |    0.069 | -0.004 |  0.132 |
| mongodb_clean  | serious_spillover |  469 | GB   | LR-2       |   0.765 |   0.752 |  0.012 | -0.049 | 0.069 |    0.034 | -0.067 |  0.066 |
| mongodb_clean  | serious_spillover |  469 | GB   | LR-full    |   0.765 |   0.789 | -0.024 | -0.08  | 0.012 |   -0.031 | -0.083 |  0.009 |
| mongodb_clean  | serious_spillover |  469 | LR-2 | open count |   0.752 |   0.715 |  0.037 | -0.007 | 0.112 |    0.08  |  0.057 |  0.121 |
| mongodb_clean  | serious_spillover |  469 | LR-2 | open share |   0.752 |   0.652 |  0.1   |  0.002 | 0.133 |    0.03  |  0.008 |  0.101 |
| mongodb_clean  | serious_rollover  |  469 | GB   | LR-2       |   0.737 |   0.733 |  0.004 | -0.049 | 0.061 |    0.03  | -0.058 |  0.06  |
| mongodb_clean  | serious_rollover  |  469 | GB   | LR-full    |   0.737 |   0.725 |  0.012 | -0.021 | 0.057 |   -0.01  | -0.025 |  0.062 |
| mongodb_clean  | serious_rollover  |  469 | LR-2 | open count |   0.733 |   0.714 |  0.019 | -0.03  | 0.088 |   -0     | -0.042 |  0.093 |
| mongodb_clean  | serious_rollover  |  469 | LR-2 | open share |   0.733 |   0.596 |  0.137 | -0.022 | 0.161 |    0.057 |  0.038 |  0.092 |

## Which inputs carry the transfer (addendum 8)

Ten organisations, 25% of the sprint; change in AUC against the full transferred model.

| outcome           | inputs              |    n |   auc |   change |      lo |      hi |   within |    w_lo |    w_hi |
|:------------------|:--------------------|-----:|------:|---------:|--------:|--------:|---------:|--------:|--------:|
| serious_spillover | full                | 3107 | 0.822 |  nan     | nan     | nan     |  nan     | nan     | nan     |
| serious_spillover | without commitment  | 3107 | 0.823 |    0.001 |  -0     |   0.003 |    0.005 |   0.003 |   0.007 |
| serious_spillover | without team record | 3107 | 0.83  |    0.008 |  -0.012 |   0.035 |    0.027 |   0.004 |   0.05  |
| serious_spillover | without issues      | 3107 | 0.8   |   -0.022 |  -0.033 |  -0.013 |   -0.022 |  -0.034 |  -0.009 |
| serious_spillover | without progress    | 3107 | 0.758 |   -0.064 |  -0.111 |  -0.038 |   -0.08  |  -0.114 |  -0.059 |
| serious_spillover | progress only       | 3107 | 0.792 |   -0.03  |  -0.055 |   0.013 |    0.004 |  -0.022 |   0.03  |
| serious_rollover  | full                | 3107 | 0.759 |  nan     | nan     | nan     |  nan     | nan     | nan     |
| serious_rollover  | without commitment  | 3107 | 0.757 |   -0.001 |  -0.004 |   0.001 |   -0.002 |  -0.006 |   0.002 |
| serious_rollover  | without team record | 3107 | 0.772 |    0.013 |  -0.001 |   0.033 |    0.014 |   0.006 |   0.028 |
| serious_rollover  | without issues      | 3107 | 0.711 |   -0.048 |  -0.065 |  -0.032 |   -0.05  |  -0.069 |  -0.026 |
| serious_rollover  | without progress    | 3107 | 0.707 |   -0.052 |  -0.094 |  -0.026 |   -0.07  |  -0.109 |  -0.044 |
| serious_rollover  | progress only       | 3107 | 0.705 |   -0.054 |  -0.078 |  -0.018 |   -0.037 |  -0.064 |  -0.003 |

## Rollover labels as known at the training cutoff (addendum 9, 29 Dec 2026)

An outside review found that the stricter label of a training sprint also counted moves made after the training cutoff. At most 0.44% of the training labels
change, no lead in this table moves by more than 0.006, and both confirmation tests keep their verdict (MongoDB: four positive leads, three clear, one of four
significant after Holm; ten organisations: all four significant). Test labels never changed and the main label is not affected. All result files
with rollover rows were run again. **The rollover rows of the sections above are the earlier ones; the files in `results/` and the paper hold the corrected values.** MariaDB was not run again.
`published` is the earlier lead, `lead` the corrected one.

| cohort          | arm         | outcome          |   checkpoint | rule       |    n |   labels_changed |   published |   lead |     lo |    hi |     p |   within |   w_lo |   w_hi |
|:----------------|:------------|:-----------------|-------------:|:-----------|-----:|-----------------:|------------:|-------:|-------:|------:|------:|---------:|-------:|-------:|
| tawos_all_clean | own         | rollover         |         0.25 | open count |  726 |            0.004 |       0.017 |  0.02  | -0.007 | 0.054 | 0.164 |    0.006 | -0.014 |  0.03  |
| tawos_all_clean | own         | rollover         |         0.25 | open share |  726 |            0.004 |       0.292 |  0.296 |  0.191 | 0.368 | 0     |    0.284 |  0.146 |  0.352 |
| tawos_all_clean | own         | rollover         |         0.5  | open count |  723 |            0.004 |       0.012 |  0.012 | -0.013 | 0.041 | 0.372 |   -0.007 | -0.032 |  0.019 |
| tawos_all_clean | own         | rollover         |         0.5  | open share |  723 |            0.004 |       0.265 |  0.265 |  0.161 | 0.335 | 0     |    0.253 |  0.112 |  0.315 |
| tawos_all_clean | own         | serious_rollover |         0.25 | open count |  726 |            0.004 |       0.078 |  0.079 |  0.026 | 0.134 | 0.002 |    0.039 | -0.016 |  0.096 |
| tawos_all_clean | own         | serious_rollover |         0.25 | open share |  726 |            0.004 |       0.166 |  0.167 |  0.077 | 0.242 | 0.001 |    0.134 |  0.036 |  0.193 |
| tawos_all_clean | own         | serious_rollover |         0.5  | open count |  723 |            0.004 |       0.079 |  0.073 |  0.022 | 0.128 | 0.004 |    0.036 | -0.01  |  0.083 |
| tawos_all_clean | own         | serious_rollover |         0.5  | open share |  723 |            0.004 |       0.138 |  0.132 |  0.045 | 0.207 | 0.004 |    0.1   |  0.004 |  0.161 |
| redhat_clean    | own         | rollover         |         0.25 | open count | 1530 |            0.002 |       0.012 |  0.009 | -0.005 | 0.032 | 0.278 |    0.001 | -0.019 |  0.009 |
| redhat_clean    | own         | rollover         |         0.25 | open share | 1530 |            0.002 |       0.314 |  0.312 |  0.237 | 0.376 | 0     |    0.259 |  0.204 |  0.311 |
| redhat_clean    | own         | rollover         |         0.5  | open count | 1530 |            0.002 |       0.027 |  0.021 |  0.005 | 0.047 | 0.004 |    0.013 | -0.013 |  0.024 |
| redhat_clean    | own         | rollover         |         0.5  | open share | 1530 |            0.002 |       0.259 |  0.254 |  0.177 | 0.313 | 0     |    0.221 |  0.184 |  0.269 |
| redhat_clean    | own         | serious_rollover |         0.25 | open count | 1530 |            0.003 |       0.165 |  0.169 |  0.126 | 0.245 | 0     |    0.142 |  0.107 |  0.165 |
| redhat_clean    | own         | serious_rollover |         0.25 | open share | 1530 |            0.003 |       0.2   |  0.204 |  0.114 | 0.316 | 0     |    0.143 |  0.052 |  0.206 |
| redhat_clean    | own         | serious_rollover |         0.5  | open count | 1530 |            0.003 |       0.165 |  0.166 |  0.118 | 0.243 | 0     |    0.132 |  0.092 |  0.157 |
| redhat_clean    | own         | serious_rollover |         0.5  | open share | 1530 |            0.003 |       0.14  |  0.142 |  0.071 | 0.214 | 0.001 |    0.096 |  0.019 |  0.142 |
| other_clean     | own         | rollover         |         0.25 | open count |  241 |            0.002 |       0.006 |  0.006 | -0.033 | 0.062 | 0.736 |   -0.006 | -0.064 |  0.072 |
| other_clean     | own         | rollover         |         0.25 | open share |  241 |            0.002 |       0.209 |  0.209 |  0.14  | 0.396 | 0     |    0.135 |  0.114 |  0.389 |
| other_clean     | own         | rollover         |         0.5  | open count |  241 |            0.002 |       0.001 |  0     | -0.057 | 0.045 | 0.947 |    0     | -0.049 |  0.044 |
| other_clean     | own         | rollover         |         0.5  | open share |  241 |            0.002 |       0.121 |  0.121 |  0.062 | 0.224 | 0.006 |    0.109 |  0.041 |  0.254 |
| other_clean     | own         | serious_rollover |         0.25 | open count |  241 |            0.002 |      -0.02  | -0.024 | -0.229 | 0.08  | 0.786 |    0.045 | -0.167 |  0.104 |
| other_clean     | own         | serious_rollover |         0.25 | open share |  241 |            0.002 |       0.054 |  0.05  | -0.029 | 0.221 | 0.255 |    0.02  |  0.01  |  0.126 |
| other_clean     | own         | serious_rollover |         0.5  | open count |  241 |            0.002 |       0.012 |  0.012 | -0.196 | 0.097 | 0.85  |    0.078 | -0.098 |  0.091 |
| other_clean     | own         | serious_rollover |         0.5  | open share |  241 |            0.002 |       0.025 |  0.025 | -0.054 | 0.086 | 0.438 |    0.04  | -0.013 |  0.082 |
| other_clean     | transferred | rollover         |         0.25 | open count |  241 |            0.001 |       0.058 |  0.056 |  0.03  | 0.098 | 0.001 |    0.036 |  0.029 |  0.12  |
| other_clean     | transferred | rollover         |         0.25 | open share |  241 |            0.001 |       0.26  |  0.259 |  0.187 | 0.417 | 0     |    0.177 |  0.157 |  0.433 |
| other_clean     | transferred | rollover         |         0.5  | open count |  241 |            0.001 |       0.045 |  0.042 |  0.022 | 0.073 | 0.001 |    0.027 |  0.02  |  0.115 |
| other_clean     | transferred | rollover         |         0.5  | open share |  241 |            0.001 |       0.166 |  0.162 |  0.112 | 0.284 | 0     |    0.135 |  0.115 |  0.362 |
| other_clean     | transferred | serious_rollover |         0.25 | open count |  241 |            0.001 |       0.099 |  0.103 |  0.03  | 0.142 | 0.007 |    0.126 |  0.038 |  0.188 |
| other_clean     | transferred | serious_rollover |         0.25 | open share |  241 |            0.001 |       0.173 |  0.176 |  0.099 | 0.368 | 0     |    0.101 |  0.082 |  0.317 |
| other_clean     | transferred | serious_rollover |         0.5  | open count |  241 |            0.001 |       0.104 |  0.104 |  0.037 | 0.142 | 0.001 |    0.113 |  0.077 |  0.172 |
| other_clean     | transferred | serious_rollover |         0.5  | open share |  241 |            0.001 |       0.117 |  0.116 |  0.071 | 0.225 | 0     |    0.074 |  0.06  |  0.258 |
| mongodb_clean   | transferred | rollover         |         0.25 | open count |  469 |            0.002 |      -0.006 | -0.005 | -0.042 | 0.021 | 0.601 |   -0.026 | -0.054 |  0.004 |
| mongodb_clean   | transferred | rollover         |         0.25 | open share |  469 |            0.002 |       0.378 |  0.379 |  0.163 | 0.486 | 0     |    0.412 |  0.159 |  0.551 |
| mongodb_clean   | transferred | rollover         |         0.5  | open count |  468 |            0.002 |       0.001 | -0.001 | -0.033 | 0.013 | 0.775 |   -0.006 | -0.05  |  0.008 |
| mongodb_clean   | transferred | rollover         |         0.5  | open share |  468 |            0.002 |       0.336 |  0.334 |  0.116 | 0.469 | 0     |    0.468 |  0.094 |  0.593 |
| mongodb_clean   | transferred | serious_rollover |         0.25 | open count |  469 |            0.002 |       0.023 |  0.025 | -0.031 | 0.123 | 0.464 |    0.03  | -0.025 |  0.156 |
| mongodb_clean   | transferred | serious_rollover |         0.25 | open share |  469 |            0.002 |       0.141 |  0.143 |  0.01  | 0.171 | 0.035 |    0.088 |  0.027 |  0.112 |
| mongodb_clean   | transferred | serious_rollover |         0.5  | open count |  468 |            0.002 |       0.025 |  0.026 | -0.005 | 0.101 | 0.153 |    0.037 |  0.005 |  0.109 |
| mongodb_clean   | transferred | serious_rollover |         0.5  | open share |  468 |            0.002 |       0.093 |  0.094 |  0     | 0.129 | 0.05  |    0.044 |  0.013 |  0.087 |
| confirm2_clean  | transferred | rollover         |         0.25 | open count | 3107 |            0.002 |       0.012 |  0.014 | -0.001 | 0.028 | 0.068 |    0.009 | -0.003 |  0.022 |
| confirm2_clean  | transferred | rollover         |         0.25 | open share | 3107 |            0.002 |       0.335 |  0.337 |  0.278 | 0.389 | 0     |    0.343 |  0.291 |  0.413 |
| confirm2_clean  | transferred | rollover         |         0.5  | open count | 3094 |            0.002 |       0.012 |  0.014 | -0.002 | 0.032 | 0.092 |    0.009 | -0.008 |  0.024 |
| confirm2_clean  | transferred | rollover         |         0.5  | open share | 3094 |            0.002 |       0.266 |  0.268 |  0.203 | 0.334 | 0     |    0.266 |  0.216 |  0.335 |
| confirm2_clean  | transferred | serious_rollover |         0.25 | open count | 3107 |            0.002 |       0.122 |  0.124 |  0.083 | 0.162 | 0     |    0.098 |  0.062 |  0.132 |
| confirm2_clean  | transferred | serious_rollover |         0.25 | open share | 3107 |            0.002 |       0.127 |  0.129 |  0.059 | 0.18  | 0     |    0.109 |  0.022 |  0.185 |
| confirm2_clean  | transferred | serious_rollover |         0.5  | open count | 3094 |            0.002 |       0.123 |  0.123 |  0.084 | 0.166 | 0     |    0.106 |  0.073 |  0.139 |
| confirm2_clean  | transferred | serious_rollover |         0.5  | open share | 3094 |            0.002 |       0.091 |  0.091 |  0.035 | 0.141 | 0     |    0.084 |  0.018 |  0.144 |

## Two-number model for decisions (addendum 10)

Ten organisations, 25% of the sprint. For the slope rows the second column is the mean predicted chance minus the observed rate; for the safest fifth it is the base rate.

| outcome           | what                    |   full |    two |    diff |      lo |      hi |
|:------------------|:------------------------|-------:|-------:|--------:|--------:|--------:|
| serious_spillover | net benefit 0.5         | 69.553 | 68.651 |   0.901 |  -0.14  |   2.264 |
| serious_spillover | net benefit 0.6         | 63.614 | 62.214 |   1.4   |  -0.317 |   4.185 |
| serious_spillover | net benefit 0.7         | 56.636 | 52.408 |   4.227 |   0.474 |  10.868 |
| serious_spillover | net benefit 0.8         | 46.604 | 38.333 |   8.272 |   0.696 |  19.853 |
| serious_spillover | net benefit 0.9         | 27.132 | 17.38  |   9.752 |   1.483 |  18.753 |
| serious_spillover | Brier                   |  0.104 |  0.114 |  -0.01  |  -0.023 |  -0.003 |
| serious_spillover | calibration slope model |  0.866 |  0.004 | nan     | nan     | nan     |
| serious_spillover | calibration slope two   |  1.073 |  0.008 | nan     | nan     | nan     |
| serious_spillover | safest fifth model      |  0.469 |  0.164 | nan     | nan     | nan     |
| serious_spillover | safest fifth two        |  0.403 |  0.164 | nan     | nan     | nan     |
| serious_spillover | safest fifth open_share |  0.399 |  0.164 | nan     | nan     | nan     |
| serious_spillover | safest fifth open_count |  0.296 |  0.164 | nan     | nan     | nan     |
| serious_rollover  | net benefit 0.5         | 51.979 | 51.11  |   0.869 |  -0.33  |   2.101 |
| serious_rollover  | net benefit 0.6         | 43.885 | 41.567 |   2.317 |   0.726 |   4.238 |
| serious_rollover  | net benefit 0.7         | 32.829 | 30.329 |   2.5   |  -1.572 |   6.518 |
| serious_rollover  | net benefit 0.8         | 20.599 | 13.647 |   6.952 |   1.787 |  11.024 |
| serious_rollover  | net benefit 0.9         |  8.433 |  2.8   |   5.632 |  -3.194 |  13.317 |
| serious_rollover  | Brier                   |  0.157 |  0.166 |  -0.01  |  -0.015 |  -0.003 |
| serious_rollover  | calibration slope model |  0.895 | -0.042 | nan     | nan     | nan     |
| serious_rollover  | calibration slope two   |  0.999 | -0.024 | nan     | nan     | nan     |
| serious_rollover  | safest fifth model      |  0.556 |  0.252 | nan     | nan     | nan     |
| serious_rollover  | safest fifth two        |  0.494 |  0.252 | nan     | nan     | nan     |
| serious_rollover  | safest fifth open_share |  0.494 |  0.252 | nan     | nan     | nan     |
| serious_rollover  | safest fifth open_count |  0.377 |  0.252 | nan     | nan     | nan     |

## Ten organisations with other weights (addendum 10)

| outcome           | over       |   lead |   org_lo |   org_hi |   leave_one_out_min |   leave_one_out_max |   leave_one_out_min_lo |   projects |   equal_weight |   eq_lo |   eq_hi |   median |   positive |
|:------------------|:-----------|-------:|---------:|---------:|--------------------:|--------------------:|-----------------------:|-----------:|---------------:|--------:|--------:|---------:|-----------:|
| serious_spillover | open_count |  0.137 |    0.1   |    0.184 |               0.13  |               0.147 |                  0.084 |         15 |          0.144 |   0.09  |   0.199 |    0.11  |         15 |
| serious_spillover | open_share |  0.131 |    0.049 |    0.167 |               0.105 |               0.15  |                  0.028 |         15 |          0.072 |   0.03  |   0.117 |    0.055 |         10 |
| serious_spillover | two        |  0.05  |    0.01  |    0.086 |               0.026 |               0.066 |                 -0.004 |         15 |          0.027 |   0.007 |   0.047 |    0.024 |         12 |
| serious_rollover  | open_count |  0.124 |    0.08  |    0.158 |               0.11  |               0.136 |                  0.064 |         17 |          0.117 |   0.065 |   0.177 |    0.107 |         15 |
| serious_rollover  | open_share |  0.129 |    0.057 |    0.166 |               0.105 |               0.143 |                  0.04  |         17 |          0.076 |   0.03  |   0.126 |    0.034 |         12 |
| serious_rollover  | two        |  0.051 |    0.033 |    0.069 |               0.046 |               0.055 |                  0.011 |         17 |          0.034 |  -0.002 |   0.072 |    0.008 |         10 |

## Rollover within 30 days, same window in training and test (addendum 11)

| cohort          | rule       |    n |   dropped |   rate |   labels_changed |   model |   lead |     lo |    hi |     p |   within |   w_lo |   w_hi |
|:----------------|:-----------|-----:|----------:|-------:|-----------------:|--------:|-------:|-------:|------:|------:|---------:|-------:|-------:|
| tawos_all_clean | open count |  715 |        11 |  0.645 |            0.039 |   0.756 |  0.057 |  0.004 | 0.115 | 0.032 |    0.017 | -0.033 |  0.079 |
| tawos_all_clean | open share |  715 |        11 |  0.645 |            0.039 |   0.756 |  0.185 |  0.098 | 0.26  | 0     |    0.144 |  0.057 |  0.197 |
| redhat_clean    | open count | 1368 |       162 |  0.736 |            0.005 |   0.791 |  0.177 |  0.121 | 0.266 | 0     |    0.145 |  0.1   |  0.183 |
| redhat_clean    | open share | 1368 |       162 |  0.736 |            0.005 |   0.791 |  0.213 |  0.128 | 0.324 | 0     |    0.158 |  0.081 |  0.232 |
| mongodb_clean   | open count |  463 |         6 |  0.696 |            0.015 |   0.743 |  0.031 | -0.014 | 0.159 | 0.239 |    0.04  |  0.002 |  0.132 |
| mongodb_clean   | open share |  463 |         6 |  0.696 |            0.015 |   0.743 |  0.148 |  0.052 | 0.183 | 0.004 |    0.094 |  0.067 |  0.129 |
| confirm2_clean  | open count | 3090 |        17 |  0.734 |            0.017 |   0.755 |  0.12  |  0.08  | 0.158 | 0     |    0.094 |  0.052 |  0.129 |
| confirm2_clean  | open share | 3090 |        17 |  0.734 |            0.017 |   0.755 |  0.124 |  0.047 | 0.183 | 0     |    0.113 |  0.014 |  0.196 |
