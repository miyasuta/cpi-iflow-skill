"""Compute test coverage from a cpi-iflow-test report.

Usage: python3 report_coverage.py docs/<design name>/test-report.md

Reads three tables of the report (see references/report.md):
  ## Cases                  ID -> Result
  ## Coverage: design rows  Kind | Design row | Cases
  ## Coverage: iFlow        Kind | Item | In design | Cases   (optional)
and prints, first, the "- Coverage:" line for the report's header and then,
after a blank line, the Markdown summary to paste under "## Coverage".

Design rows: a row is "run" when at least one of its cases has the result
Pass or Fail, and "passed" when it has cases and all of them are Pass.
iFlow items: an item is "run" when at least one case is listed for it
(the case's message log showed the step or route).
"""
import re
import sys

RUN_RESULTS = {"Pass", "Fail"}


def _table(text, heading):
    """Return the rows (lists of cells) of the first table under `heading`."""
    m = re.search(r"^" + re.escape(heading) + r"\s*$", text, re.M)
    if not m:
        return None
    rows = []
    started = False
    for line in text[m.end():].splitlines():
        s = line.strip()
        if s.startswith("#"):
            break
        if s.startswith("|"):
            started = True
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                continue
            rows.append(cells)
        elif started and s:
            break
    return rows[1:] if rows else []  # drop the header row


def _case_ids(cell):
    return [c.strip() for c in cell.split(",") if c.strip() and c.strip() not in {"—", "-"}]


def parse_report(text):
    cases = _table(text, "## Cases")
    design = _table(text, "## Coverage: design rows")
    if cases is None or design is None:
        raise ValueError("the report needs '## Cases' and '## Coverage: design rows'")
    return {
        "results": {r[0]: r[1] for r in cases if len(r) >= 2},
        "design": [(r[0], r[1], _case_ids(r[2])) for r in design if len(r) >= 3],
        "iflow": [(r[0], r[1], r[2].lower() == "yes", _case_ids(r[3])) for r in t if len(r) >= 4]
        if (t := _table(text, "## Coverage: iFlow")) else None,  # no section or no table
    }


def compute(parsed):
    results = parsed["results"]
    design = {}
    for kind, row, ids in parsed["design"]:
        for i in ids:
            if i not in results:
                raise ValueError(f"case {i} of design row '{kind} {row}' is not in '## Cases'")
        got = [results[i] for i in ids]
        run = any(g in RUN_RESULTS for g in got)
        passed = bool(got) and all(g == "Pass" for g in got)
        for k in (kind, "All"):
            t, r, p = design.get(k, (0, 0, 0))
            design[k] = (t + 1, r + run, p + passed)
    out = {"design": design, "iflow": None, "iflow_not_run": [], "iflow_not_in_design": []}
    if parsed["iflow"] is not None:
        iflow = {}
        for kind, item, in_design, ids in parsed["iflow"]:
            for i in ids:
                if i not in results:
                    raise ValueError(f"case {i} of iFlow item '{kind} {item}' is not in '## Cases'")
            run = bool(ids)
            for k in (kind, "All"):
                t, r = iflow.get(k, (0, 0))
                iflow[k] = (t + 1, r + run)
            if not run:
                out["iflow_not_run"].append(f"{kind} {item}")
            if not in_design:
                out["iflow_not_in_design"].append(f"{kind} {item}")
        out["iflow"] = iflow
    return out


def _pct(n, total):
    return f"{n} ({round(100 * n / total)}%)" if total else str(n)


def _ordered(d):
    return [k for k in d if k != "All"] + ["All"]


def summary_line(c):
    t, r, p = c["design"]["All"] if c["design"] else (0, 0, 0)
    line = f"- Coverage: design rows {r}/{t} run, {p}/{t} passed; "
    if c["iflow"] is None:
        return line + "iFlow not computed (see '## Coverage: iFlow')"
    it, ir = c["iflow"]["All"] if c["iflow"] else (0, 0)
    return line + f"iFlow {ir}/{it} run"


def render(c):
    lines = ["| Coverage | Kind | Items | Run | Passed |", "|---|---|---|---|---|"]
    for k in _ordered(c["design"]):
        t, r, p = c["design"][k]
        lines.append(f"| Design rows | {k} | {t} | {_pct(r, t)} | {_pct(p, t)} |")
    if c["iflow"] is None:
        lines += ["", "iFlow coverage: not computed (no table under '## Coverage: iFlow')."]
    else:
        for k in _ordered(c["iflow"]):
            t, r = c["iflow"][k]
            lines.append(f"| iFlow | {k} | {t} | {_pct(r, t)} | |")
        if c["iflow_not_run"]:
            lines += ["", "iFlow items not run: " + ", ".join(c["iflow_not_run"])]
        if c["iflow_not_in_design"]:
            lines += ["", "iFlow items not in the design: " + ", ".join(c["iflow_not_in_design"])]
    return "\n".join(lines)


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        text = f.read()
    try:
        c = compute(parse_report(text))
        print(summary_line(c))
        print()
        print(render(c))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
