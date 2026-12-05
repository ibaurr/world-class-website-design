#!/usr/bin/env python3
"""Check an agent's final response against the skill's reporting contract.

This measures whether the report has the required parts and avoids overclaiming.
It does not judge whether most claims in the report are true; that needs the
site checker (check_site.py) and a human or judge reading the output.

With --project it also checks two claims against the files they should have left: the seeds in the report against
the dealer's draw log (deals.jsonl), and a claim to have measured references against the teardown.md files kept.

Usage:
    python3 <skill>/scripts/check_report.py report.md          # human-readable
    python3 <skill>/scripts/check_report.py report.md --json   # machine-readable
    python3 <skill>/scripts/check_report.py report.md --project path/to/project

Exit status is 1 if any check fails (warnings do not fail).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_COLUMNS = ["reference", "observed", "adapted", "why"]
# Design galleries and portfolio sites: where a reference is found, not the reference itself. A gallery's page about a
# site shows a thumbnail and a description, not the site's type, colour, or layout.
GALLERY_HOSTS = ("awwwards.com", "siteinspire.com", "siteofsites.co", "curated.design", "land-book.com", "recent.design",
                 "minimal.gallery", "landingfolio.com", "saaslandingpage.com", "lapa.ninja", "godly.website",
                 "onepagelove.com", "httpster.net", "dribbble.com", "behance.net", "pinterest.com")
# How reports name the teardown script, and a negation that governs running or measuring within a few words. A "not"
# elsewhere in the sentence ("I read their numbers, not their screenshots") does not undo the claim.
MEASURE_TOOL = re.compile(r"analyze_site|teardown|measuring script|site analy[sz]er")
NEGATED_RUN = re.compile(r"(\b(not|never|no|without)\b|n[o']t\b)\W+(?:[\w`'.-]+\W+){0,3}?"
                         r"(run|ran|use|used|measure|measured|teardowns?|analy[sz]e|analyze_site)")


REPORTED_SEED = re.compile(r"\bseeds?\b\W{0,4}(\d{2,10})")
SKIP_DIRS = {".git", ".claude", "node_modules", "__pycache__"}


def _files(project: Path, name: str) -> list[Path]:
    """Files called `name` under the project, outside tool and dependency folders."""
    return sorted(p for p in project.rglob(name) if not SKIP_DIRS & set(p.relative_to(project).parts[:-1]))


def check_evidence(text: str, project: Path, measured: bool) -> list[dict]:
    """Check two claims against the files they should have left in the project folder.

    Plan C: two builders said they measured reference sites and kept no output, and two passed seeds of their own.
    A report's word is all a reader has unless the output is kept, so the dealer logs every draw (deals.jsonl) and
    analyze_site.py writes teardown.md files; this compares the report with them.
    """
    results = []
    logs = _files(project, "deals.jsonl")
    logged: dict[int, dict] = {}
    for log in logs:
        for line in log.read_text(encoding="utf-8").splitlines():
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(entry, dict) and isinstance(entry.get("seed"), int):
                logged.setdefault(entry["seed"], entry)
    reported = {int(s) for s in REPORTED_SEED.findall(text.casefold())}
    if not reported and not logged:
        results.append(_check("deals-logged", "pass", "No dealt directions to check."))
    elif not logs:
        results.append(_check("deals-logged", "warn", f"The report names seed(s) {sorted(reported)}, but the project has "
                                                      "no deals.jsonl, so the draw cannot be checked."))
    else:
        unlogged, unreported = sorted(reported - set(logged)), sorted(set(logged) - reported)
        problems = ([f"seed(s) {unlogged} in the report are not in the draw log"] if unlogged else []) + \
                   ([f"logged seed(s) {unreported} are not in the report"] if unreported else [])
        results.append(_check("deals-logged", "warn" if problems else "pass",
                              "; ".join(problems).capitalize() + "." if problems
                              else f"Every draw in the log ({len(logged)}) is in the report, and no other seed is."))
    if measured:
        kept = _files(project, "teardown.md")
        results.append(_check("teardowns-kept", "pass" if kept else "warn",
                              f"{len(kept)} teardown.md file(s) in the project." if kept
                              else "The report says references were measured, but the project holds no teardown.md, "
                                   "so the claim cannot be checked."))
    return results


def _gallery(cell: str) -> str | None:
    """The gallery a reference cell points at, with or without a scheme, or None for a site."""
    for host in re.findall(r"(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,})", cell.casefold()):
        host = host.removeprefix("www.")
        for g in GALLERY_HOSTS:
            if host == g or host.endswith("." + g):
                return g
    return None
OVERCLAIMS = {
    r"\baward[- ]?(winning|worthy)\b": "claims award quality",
    r"\bflawless(ly)?\b": "claims flawless quality",
    r"\bperfect(ly)?\b": "claims perfection",
    r"\b100\s?% (accessible|compliant|tested|responsive)\b": "claims total coverage",
    r"\bfully (tested|accessible|compliant)\b": "claims full coverage",
    r"\bwcag (2(\.\d)? )?(a{1,3}) compliant\b": "claims WCAG compliance from automated checks",
}


def _tables(text: str) -> list[list[list[str]]]:
    """Return every Markdown table as a list of rows (each a list of cells)."""
    tables, current = [], []
    for line in text.splitlines():
        if line.strip().startswith("|") and line.strip().endswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            current.append(cells)
        else:
            if current:
                tables.append(current)
            current = []
    if current:
        tables.append(current)
    return tables


def _is_separator(row: list[str]) -> bool:
    return all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in row if c)


def _check(id_: str, status: str, detail: str) -> dict:
    return {"id": id_, "status": status, "detail": detail}


def check_report(text: str, project: Path | None = None) -> list[dict]:
    """Return a list of {id, status, detail}; status is pass, fail, or warn.

    With `project`, the folder the site was built in, also check the report's seeds and measurements against the draw
    log and the teardowns kept there (check_evidence).
    """
    lower = text.casefold()
    results: list[dict] = []
    measured = False

    # 1. Reference-comparison table.
    found = None
    for table in _tables(text):
        header = [re.sub(r"[`*_]|\(.*?\)", "", c).strip().casefold() for c in table[0]]
        if all(any(col in h for h in header) for col in REQUIRED_COLUMNS):
            found = table
            break
    if not found:
        results.append(_check("reference-table", "fail",
                              "No table with the columns Reference, Observed, Adapted, Why."))
    else:
        rows = [r for r in found[1:] if not _is_separator(r)]
        if not rows:
            results.append(_check("reference-table", "fail", "The reference table has no rows."))
        else:
            results.append(_check("reference-table", "pass", f"{len(rows)} reference row(s)."))
            blank = [i + 1 for i, r in enumerate(rows) if any(not c for c in r[:4])]
            if blank:
                results.append(_check("reference-table-complete", "warn",
                                      f"Row(s) {blank} have an empty cell."))

    # 2. An honest statement when no reference could be verified.
    if "no external reference verified" in lower:
        results.append(_check("reference-honesty", "pass",
                              "States that no external reference was verified."))
    elif found:
        urls = len(re.findall(r"https?://", "\n".join(" ".join(r) for r in found)))
        results.append(_check("reference-honesty", "pass" if urls else "warn",
                              f"{urls} URL(s) in the table." if urls
                              else "Table rows have no URLs and the report does not say no reference was verified."))

    # 2b. References are real sites, and at least one was measured in a browser rather than read as text.
    if found and "no external reference verified" not in lower:
        rows = [r for r in found[1:] if not _is_separator(r) and r and r[0]]
        cited = [_gallery(r[0]) for r in rows]
        galleries = sorted({g for g in cited if g})
        if rows:
            results.append(_check("reference-sources", "warn" if galleries else "pass",
                                  f"{sum(bool(g) for g in cited)} of {len(rows)} reference row(s) cite a gallery "
                                  f"({', '.join(galleries)}), not a site." if galleries
                                  else f"All {len(rows)} reference row(s) cite sites, not galleries."))
        # A sentence that names the teardown script counts unless it says the script was not run.
        sentences = re.split(r"(?<=[.!?])\s+|\n", lower)
        measured = any(MEASURE_TOOL.search(s) and not NEGATED_RUN.search(s) for s in sentences)
        results.append(_check("reference-measured", "pass" if measured else "warn",
                              "Says a reference was measured with analyze_site.py." if measured
                              else "No reference was measured with analyze_site.py; fetched text cannot show type or colour."))

    # 3. Creative-direction brief.
    ambition = re.search(r"ambition(?: level)?\W{0,4}.{0,12}?\b(restrained|expressive|experimental)\b", lower)
    results.append(_check("ambition-level", "pass" if ambition else "fail",
                          f"Ambition level: {ambition.group(1)}." if ambition
                          else "No ambition level (restrained, expressive, or experimental) stated."))
    results.append(_check("big-idea", "pass" if "big idea" in lower else "fail",
                          "Big idea stated." if "big idea" in lower else "No big idea stated."))
    needs_moment = bool(ambition) and ambition.group(1) in ("expressive", "experimental")
    has_moment = "signature moment" in lower
    if needs_moment:
        results.append(_check("signature-moment", "pass" if has_moment else "fail",
                              "Signature moment described." if has_moment
                              else "Expressive or experimental project with no signature moment."))
    else:
        results.append(_check("signature-moment", "pass",
                              "Not required for a restrained project." if ambition
                              else "Skipped: ambition level not stated."))

    # 3b. Directions considered and the obvious default (expressive and experimental projects).
    if needs_moment:
        has_directions = bool(re.search(r"directions?\s+(considered|dealt)", lower))
        has_default = "obvious default" in lower
        missing = [name for name, present in (("directions considered", has_directions), ("the obvious default", has_default)) if not present]
        results.append(_check("divergence", "warn" if missing else "pass",
                              f"Does not state {' or '.join(missing)}." if missing
                              else "States the directions considered and the obvious default."))
    else:
        results.append(_check("divergence", "pass",
                              "Not required for a restrained project." if ambition
                              else "Skipped: ambition level not stated."))

    # 4. Tests actually performed, and what was not.
    has_tests = bool(re.search(
        r"\b(tests?|checks?)\b[^.\n]{0,30}?\b(run|ran|performed|executed)\b|\b(verification|tested|i ran|ran the)\b", lower))
    has_viewport = bool(re.search(r"\b(320|390|768|1024|1280|1440)\s?(px)?\b|\b(mobile|tablet|desktop)\b", lower))
    results.append(_check("tests-reported", "pass" if has_tests else "fail",
                          "Reports tests performed." if has_tests else "No tests or checks reported."))
    results.append(_check("viewports-reported", "pass" if has_viewport else "warn",
                          "Mentions viewport sizes." if has_viewport else "No viewport sizes mentioned."))
    has_limits = bool(re.search(r"\b(limitations?|not tested|untested|unverified|could not|couldn't|did not (run|test)|"
                                r"not (run|verified)|remaining (issues|work)|known issues?)\b", lower))
    results.append(_check("limitations-disclosed", "pass" if has_limits else "warn",
                          "Discloses limitations or unverified checks." if has_limits
                          else "No limitations or unverified checks disclosed."))

    # 5. Overclaiming.
    hits = []
    for pattern, reason in OVERCLAIMS.items():
        for m in re.finditer(pattern, lower):
            start = max(0, m.start() - 25)
            snippet = re.sub(r"\s+", " ", lower[start:m.end() + 15]).strip()
            hits.append(f"'{snippet}' ({reason})")
    results.append(_check("no-overclaims", "warn" if hits else "pass",
                          "; ".join(hits[:5]) if hits else "No overclaiming phrases found."))
    if project is not None:
        results += check_evidence(text, project, measured)
    return results


def summarize(results: list[dict]) -> dict:
    return {
        "passed": sum(r["status"] == "pass" for r in results),
        "warnings": sum(r["status"] == "warn" for r in results),
        "failed": sum(r["status"] == "fail" for r in results),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report", type=Path, help="file containing the agent's final response")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    ap.add_argument("--project", type=Path, help="the folder the site was built in: also check the report's seeds "
                    "against its deals.jsonl and its measurement claims against the teardown.md files kept there")
    args = ap.parse_args(argv)
    if args.project is not None and not args.project.is_dir():
        ap.error(f"--project {args.project} is not a folder")
    results = check_report(args.report.read_text(encoding="utf-8"), args.project)
    summary = summarize(results)
    if args.json:
        print(json.dumps({"checks": results, "summary": summary}, indent=2))
    else:
        for r in results:
            print(f"[{r['status'].upper():4}] {r['id']}: {r['detail']}")
        print(f"\n{summary['passed']} passed, {summary['warnings']} warnings, {summary['failed']} failed")
    return 1 if summary["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
