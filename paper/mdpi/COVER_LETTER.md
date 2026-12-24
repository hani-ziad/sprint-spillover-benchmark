Hani AbuSharkh  
Higher Colleges of Technology, Al Ain, United Arab Emirates  
United Arab Emirates University, Al Ain, United Arab Emirates  
habusharkh@hct.ac.ae  

24 December 2026

To the Editor-in-Chief, Information (MDPI)

Dear Editor,

On behalf of my co-authors, Aisha Saif Hamdan Hamood Alderei and Salama Rashed Nasser Saeed Alshamsi (Higher Colleges of Technology), I am submitting the manuscript "What Predicts Sprint Spillover Without Hindsight? A Two-Source Benchmark of Feature Families on Public Jira Data" for consideration as an Article in Information.

Scrum teams want early warning that a sprint will leave committed work unfinished. Published models for this are hard to compare, because each uses its own features, labels, data, and protocol, and because a Jira export shows how a sprint ended, not what the team could see at the time. The manuscript replays the change log to rebuild what was known at each prediction time, and compares earlier feature families with four new planning-time features under one protocol, on 2,406 sprints from 26 TAWOS projects and 5,091 sprints from 17 Red Hat projects.

The main findings are these. The four new features improve the ranking of serious spillover at planning time in both sources (0.041 AUC on TAWOS and 0.083 on Red Hat), within projects as well, and this holds under three learners and, in seven of eight cases, at other thresholds of the serious-spillover label. During a sprint, the full feature set beats the iteration counts of earlier work in both sources. Burndown-shape indicators add no clear gain to simple progress counts. A model trained on one organization's projects ranks serious spillover in another's. The manuscript also reports what does not hold: gains for plain spillover do not survive on Red Hat, and one comparison depends on the learner. I believe the study fits the journal's scope in information systems and software engineering data.

Two points I would like to state openly:

1. Related work by the authors. A conference paper, "Predicting sprint outcomes from reconstructed Jira state: Count baselines and a leakage audit" (H. AbuSharkh, S. Bouktif, A. S. H. H. Alderei, and S. R. N. S. Alshamsi), is under review at IEEE CCECE 2027 and is cited in the manuscript. It is uploaded with this submission as a file for the editor and reviewers, so that the overlap can be judged directly. The two papers differ as follows.

| | Conference paper (under review) | This manuscript |
|---|---|---|
| Question | Can sprint outcomes be ranked without hindsight, and does a learned model beat simple counts? A leakage audit. | Which family of features predicts spillover, and what do four new planning-time features add? |
| Data | 8 TAWOS projects (2,602 sprints); 10 outside projects | 26 TAWOS projects (7 of the 8) and 17 Red Hat projects (7,497 nonempty sprints); the same 10 outside projects in one robustness check |
| Outcomes | Late closure and spillover | Spillover and serious spillover (at least 30% of committed issues unresolved); no late closure |
| Comparison | Classifiers against learning-free count and rate rules | Earlier published feature families against each other and against four new features |
| Protocol | Time-ordered splits and leave-one-project-out | Training only on sprints finished before each test sprint (primary), twelve Holm-adjusted comparisons, two cohorts |
| Shared | Reconstruction code; the spillover label | Both reused and credited |

The spillover label appears in both papers. The conference paper finds that counts rank plain spillover about as well as a learned model on its eight projects; this manuscript's results on plain spillover agree with that, and its positive findings concern serious spillover and the new features, which the conference paper does not study. No table, figure, or number is taken from the conference paper; every result was computed for this manuscript.

2. Data and code. The code, the reconstructed data, and every result file are public at https://github.com/hani-ziad/sprint-spillover-benchmark.

The manuscript is not under consideration by another journal. A Supplementary Material file is submitted with it. The authors have no conflicts of interest, and all have read and approved the manuscript.

Thank you for considering this work.

Yours sincerely,  
Hani AbuSharkh (corresponding author)
