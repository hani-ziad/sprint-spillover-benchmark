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
