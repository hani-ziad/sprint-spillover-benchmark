"""Merge the pulls of several Jira Cloud sites into one pull file (28 Dec 2026).

Issue, sprint and board ids are unique only inside one Jira site, so each site's ids are shifted by a fixed offset
(site number x 100,000,000 for issues, x 1,000,000 for sprints and boards, x 1,000,000,000 for change-log ids) in the issue records and in the Sprint
change-log values. Nothing else is changed. The result goes through data_export/outside/convert_jira.py as one cohort.

    python data_export/third/merge_pulls.py data/raw/other_pull/other_pull.json onap_pull.json.gz sonar_pull.json.gz percona_pull.json.gz
"""
import gzip, json, re, sys
from pathlib import Path


def shift_ids(text, off):
    if text is None or str(text).strip() == "":
        return text
    return re.sub(r"\d+", lambda m: str(int(m.group()) + off), str(text))


def main(out, *srcs):
    merged = {"origin": [], "pulled": [], "issues": [], "errors": [], "scanned": {}}
    for n, src in enumerate(srcs):
        p = Path(out).parent / src
        P = json.load(gzip.open(p) if p.suffix == ".gz" else open(p))
        io, so = n * 100_000_000, n * 1_000_000
        assert max(int(i["id"]) for i in P["issues"]) < 100_000_000
        assert max((int(c[0]) for i in P["issues"] for c in i["ch"]), default=0) < 1_000_000_000
        assert max((s["id"] for i in P["issues"] for s in i["spr"]), default=0) < 1_000_000
        for i in P["issues"]:
            i["id"] = str(int(i["id"]) + io)
            for s in i["spr"]:
                s["id"] += so
                if s.get("boardId") is not None:
                    s["boardId"] += so
            for c in i["ch"]:
                c[0] = str(int(c[0]) + n * 1_000_000_000)      # change-log ids, unique per site only
                if c[1] == "Sprint":
                    c[2], c[3] = shift_ids(c[2], so), shift_ids(c[3], so)
            merged["issues"].append(i)
        merged["origin"].append(P["origin"]); merged["pulled"].append(P["pulled"])
        merged["errors"] += P["errors"]; merged["scanned"].update(P["scanned"])
        print(src, P["origin"], len(P["issues"]), "issues, offsets", io, so)
    Path(out).write_text(json.dumps(merged), encoding="utf-8")
    print("merged", len(merged["issues"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
