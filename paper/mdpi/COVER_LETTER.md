Hani AbuSharkh
Higher Colleges of Technology, Al Ain, United Arab Emirates
United Arab Emirates University, Al Ain, United Arab Emirates
habusharkh@hct.ac.ae

24 December 2026

To the Editor-in-Chief, Information (MDPI)

Dear Editor,

I am submitting the manuscript "What Predicts Sprint Spillover Without Hindsight? A Two-Source Benchmark of Feature Families on Public Jira Data" for consideration as an Article in Information.

Scrum teams want early warning that a sprint will leave committed work unfinished. Published models for this are hard to compare, because each uses its own features, labels, data, and protocol, and because a Jira export shows how a sprint ended, not what the team could see at the time. The manuscript replays the change log to rebuild what was known at each prediction time, and compares earlier feature families with four new planning-time features under one protocol, on 2,406 sprints from 26 TAWOS projects and 5,091 sprints from 17 Red Hat projects.

The main findings are these. The four new features improve the ranking of serious spillover at planning time in both sources (0.041 AUC on TAWOS and 0.083 on Red Hat), within projects as well, and this holds under three learners. During a sprint, the full feature set beats the iteration counts of earlier work in both sources. Burndown-shape indicators add no clear gain to simple progress counts. A model trained on one organization's projects ranks serious spillover in another's. The manuscript also reports what does not hold: gains for plain spillover do not survive on Red Hat, and one comparison depends on the learner. I believe the study fits the journal's scope in information systems and software engineering data.

Three points I would like to state openly:

1. Related work by the author. A conference paper, "Predicting sprint outcomes from reconstructed Jira state: Count baselines and a leakage audit" (H. AbuSharkh, S. Bouktif, A. S. H. H. Alderei, and S. R. N. S. Alshamsi), is under review at IEEE CCECE 2027 and is cited in the manuscript. It audits leakage in sprint labels on eight TAWOS projects. The present manuscript reuses the reconstruction code developed for that paper, seven of its eight projects, and its ten outside projects. It asks a different question (which kind of signal predicts spillover), adds 19 TAWOS projects and the Red Hat source, and reports no result from the conference paper; every number was computed for this manuscript. I can send the conference paper on request.

2. Use of generative AI. Claude (Anthropic) was used as a coding and writing assistant under my instructions. The Materials and Methods section and the Acknowledgments describe what it did. Every number in the text and tables is written by scripts from the result files, and an automated test compares each verbal claim with those files. I reviewed the manuscript and take full responsibility for it.

3. Data and code. The code, the reconstructed data, and every result file are public at https://github.com/hani-ziad/sprint-spillover-benchmark.

The manuscript is not under consideration by another journal. A Supplementary Material file is submitted with it. I have no conflicts of interest.

Thank you for considering this work.

Yours sincerely,

Hani AbuSharkh
