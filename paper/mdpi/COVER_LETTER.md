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

A related conference paper by the same group, "Predicting sprint outcomes from reconstructed Jira state: Count baselines and a leakage audit," is under review at IEEE CCECE 2027. It is cited in the manuscript and uploaded as non-published material. The two share the reconstruction code, seven TAWOS projects, and the spillover label; this manuscript asks a different question on 36 further projects, studies serious spillover and four new features, and reuses no result or figure.

The code, the reconstructed data, and every result file are public at https://github.com/hani-ziad/sprint-spillover-benchmark.

The manuscript is not under consideration by another journal. A Supplementary Material file is submitted with it. The authors have no conflicts of interest, and all have read and approved the manuscript.

Thank you for considering this work.

Yours sincerely,  
Hani AbuSharkh (corresponding author)
