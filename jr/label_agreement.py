"""Score the hand check of the labels once both raters have finished (28 Dec 2026).

    python -m jr.label_agreement rater1.xlsx rater2.xlsx
Rating values: Finished / Not finished / Cannot tell (sheet "Ratings", columns "No", "Finished by planned end?", "Evidence").
"""
import sys

import pandas as pd
from sklearn.metrics import cohen_kappa_score

import jr

ANS, EV = "Finished by planned end?", "Evidence"


def main(a, b):
    k = pd.read_csv(jr.ROOT / "label_check" / "KEY_do_not_open_before_rating.csv")
    r = [pd.read_excel(p, sheet_name="Ratings").set_index("No")[[ANS, EV]].add_suffix(f"_{i}") for i, p in enumerate((a, b), 1)]
    d = k.set_index("no").join(r[0]).join(r[1])
    x, y = d[ANS + "_1"], d[ANS + "_2"]; both = x.notna() & y.notna()
    print("rated by both", int(both.sum()), "kappa, three answers", round(cohen_kappa_score(x[both], y[both]), 3))
    c = both & (x != "Cannot tell") & (y != "Cannot tell")
    print("decided by both", int(c.sum()), "kappa, two answers", round(cohen_kappa_score(x[c], y[c]), 3))
    g = d[c & (x == y)]
    print(g.groupby("status")[ANS + "_1"].value_counts(normalize=True).unstack(fill_value=0).round(3))
    h = g[(g[EV + "_1"] != "Status history only") & (g[EV + "_2"] != "Status history only")]
    print("without status history only, n =", len(h)); print(h.groupby("status")[ANS + "_1"].value_counts(normalize=True).unstack(fill_value=0).round(3))


if __name__ == "__main__":
    main(*sys.argv[1:3])
