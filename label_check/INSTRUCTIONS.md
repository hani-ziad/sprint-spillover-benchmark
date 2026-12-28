# Hand check of the "left over" label: instructions for the two raters

Purpose: the paper says an issue was left over when Jira shows it unresolved at the sprint's planned end. We need two
people to say, without seeing that label, whether the work was really finished by then.

1. Work alone. Do not talk about any issue with the other rater until both sheets are handed in.
2. Do not open the file `KEY_do_not_open_before_rating.csv`.
3. For each row, open the link and read the description, the comments, linked pull requests and the history.
4. Answer in "Finished by planned end?":
   - **Finished**: the evidence says the work itself was done by the planned end date, even if the ticket was closed later.
   - **Not finished**: work clearly went on, or had not started, after that date.
   - **Cannot tell**: the page does not say. Use this freely. Do not guess.
5. In "Evidence", name what decided it: comment, pull request, status history, other, or none. If the ticket's closing date
   is your only evidence, choose "status history only", because that is close to the label itself.
6. Add a short note if something is odd (page missing, issue split, moved to another project).

Do the first 10 rows, then stop and tell Hani if the instructions are unclear. Nobody may change them after row 10.

What we will report, whatever it shows: agreement between the two raters (Cohen's kappa), and the share of "unresolved" and
"rolled over" issues that the raters call not finished, overall and without the "status history only" rows.
The sample: 150 issues, 100 from Red Hat and 50 from ONAP, SonarSource and Percona, drawn at random within three label groups.
