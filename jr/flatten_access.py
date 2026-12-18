"""Write paper/ieee_access/access_paper_flat.tex: the IEEE Access file with every number macro expanded.

The submission portal reads the LaTeX source directly (language check, metadata extraction) and does not
expand \\newcommand macros, so numbers written as macros vanish from the abstract it extracts. This script
removes the zero-argument \\newcommand definitions and writes their values in place. The compiled PDF is
the same.

    python -m jr.flatten_access      (after jr.build_access)
"""
import re
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "paper" / "ieee_access"


def flatten(s: str) -> str:
    pat = re.compile(r"\\newcommand\{\\([A-Za-z]+)\}\{")
    defs, spans = {}, []
    for m in pat.finditer(s):
        j, depth = m.end(), 1
        while depth:
            c = s[j]
            if c == "\\":
                j += 2
                continue
            depth += (c == "{") - (c == "}")
            j += 1
        defs[m.group(1)] = s[m.end():j - 1]
        spans.append((m.start(), j))
    out, p = [], 0
    for a, b in spans:
        out.append(s[p:a])
        p = b + 1 if s[b:b + 1] == "\n" else b
    out.append(s[p:])
    t = "".join(out)
    # TeX swallows the white space after a control word; an empty group after it is consumed
    use = re.compile(r"\\([A-Za-z]+)(\{\}|[ \t]*\n?[ \t]*(?=\S)|)")
    for _ in range(8):
        t2 = use.sub(lambda m: defs[m.group(1)] if m.group(1) in defs else m.group(0), t)
        if t2 == t:
            break
        t = t2
    assert not [n for n in defs if re.search(r"\\" + n + r"(?![A-Za-z])", t)]
    return t


if __name__ == "__main__":
    t = flatten((D / "access_paper.tex").read_text())
    (D / "access_paper_flat.tex").write_text(t)
    print("wrote access_paper_flat.tex", len(t))
