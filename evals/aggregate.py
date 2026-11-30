#!/usr/bin/env python3
"""Aggregate scored eval runs into a baseline-versus-skill comparison.

Each run is one JSON file, scored with evals/rubric.md:

    {
      "brief": "saas-landing",
      "condition": "baseline" | "with-skill",
      "run": 1,
      "judge": "human" | "llm:<model>",
      "judge_passes": 1,            (optional: how many scoring passes were averaged; default 1)
      "scores": {"design": 2.5, "usability": 3, "creativity": 2, "content": 3},
      "integrity": {"invented_claims": 0, "false_test_claims": 0},
      "blockers": []
    }

Usage:
    python3 evals/aggregate.py evals/results

Rules this script enforces so the numbers stay honest:
  * Usability is forced to 0 for any run that lists a blocker, as the rubric says.
  * Blockers and integrity counts are reported separately, never averaged in.
  * Cells with fewer than 3 runs are flagged as anecdotal.
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

WEIGHTS = {"design": 0.4, "usability": 0.3, "creativity": 0.2, "content": 0.1}
CONDITIONS = ("baseline", "with-skill")
MIN_RUNS = 3


def total(scores: dict) -> float:
    """Weighted total on a 0 to 100 scale from 0 to 4 criterion scores."""
    return round(100 * sum(WEIGHTS[c] * scores[c] for c in WEIGHTS) / 4, 2)


def validate(run: dict, source: str) -> list[str]:
    problems = []
    for key in ("brief", "condition", "run", "scores"):
        if key not in run:
            problems.append(f"{source}: missing '{key}'")
    if problems:
        return problems
    if run["condition"] not in CONDITIONS:
        problems.append(f"{source}: condition must be one of {CONDITIONS}, got {run['condition']!r}")
    # A site scored by several judge passes is recorded as the mean, with judge_passes set to how many
    # passes were averaged. A mean of n scores in steps of 0.5 is a multiple of 1/(2n), allowing for
    # rounding to two decimals.
    passes = run.get("judge_passes", 1)
    if not isinstance(passes, int) or isinstance(passes, bool) or passes < 1:
        problems.append(f"{source}: judge_passes must be a whole number of 1 or more, got {passes!r}")
        passes = 1
    for criterion in WEIGHTS:
        value = run["scores"].get(criterion)
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 4:
            problems.append(f"{source}: scores.{criterion} must be a number from 0 to 4, got {value!r}")
        elif abs(value - round(value * 2 * passes) / (2 * passes)) > 0.005:
            what = "in steps of 0.5" if passes == 1 else f"a mean of {passes} scores in steps of 0.5"
            problems.append(f"{source}: scores.{criterion} must be {what}, got {value}")
    return problems


def effective_scores(run: dict) -> dict:
    """Apply the rubric rule: any blocker means Usability is scored 0."""
    scores = dict(run["scores"])
    if run.get("blockers"):
        scores["usability"] = 0
    return scores


def load(directory: Path) -> tuple[list[dict], list[str]]:
    runs, problems = [], []
    files = sorted(directory.rglob("*.json"))
    for file in files:
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            problems.append(f"{file}: invalid JSON ({exc})")
            continue
        found = validate(data, str(file))
        problems += found
        if not found:
            data["_source"] = str(file)
            runs.append(data)
    return runs, problems


def build_report(runs: list[dict]) -> str:
    cells: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for run in runs:
        cells[(run["brief"], run["condition"])].append(run)

    lines = ["# Eval results", ""]
    briefs = sorted({b for b, _ in cells})

    lines += ["## Score by brief (0 to 100)", "",
              "| Brief | Baseline mean (min to max, n) | With skill mean (min to max, n) | Difference |",
              "| --- | --- | --- | --- |"]
    deltas, thin = [], []
    for brief in briefs:
        row, means = [brief], {}
        for cond in CONDITIONS:
            group = cells.get((brief, cond), [])
            if not group:
                row.append("no runs")
                continue
            totals = [total(effective_scores(r)) for r in group]
            means[cond] = statistics.mean(totals)
            row.append(f"{means[cond]:.1f} ({min(totals):.1f} to {max(totals):.1f}, n={len(group)})")
            if len(group) < MIN_RUNS:
                thin.append(f"{brief} / {cond} (n={len(group)})")
        if len(means) == 2:
            delta = means["with-skill"] - means["baseline"]
            deltas.append(delta)
            row.append(f"{delta:+.1f}")
        else:
            row.append("n/a")
        lines.append("| " + " | ".join(row) + " |")

    lines += ["", "## Overall", ""]
    if deltas:
        lines += [
            f"- Briefs with both conditions: {len(deltas)}",
            f"- Mean difference (with skill minus baseline): {statistics.mean(deltas):+.1f} points",
            f"- Improved: {sum(d > 0 for d in deltas)}, unchanged: {sum(d == 0 for d in deltas)}, "
            f"regressed: {sum(d < 0 for d in deltas)}",
        ]
    else:
        lines.append("- No brief has runs in both conditions yet, so there is nothing to compare.")
    if thin:
        lines += ["", f"> **Anecdotal:** these cells have fewer than {MIN_RUNS} runs, so differences may be noise: "
                      + "; ".join(thin) + "."]

    lines += ["", "## Mean criterion score by condition (0 to 4)", "",
              "| Criterion | Weight | Baseline | With skill |", "| --- | --- | --- | --- |"]
    for criterion, weight in WEIGHTS.items():
        row = [criterion.title(), f"{int(weight * 100)}%"]
        for cond in CONDITIONS:
            values = [effective_scores(r)[criterion] for r in runs if r["condition"] == cond]
            row.append(f"{statistics.mean(values):.2f}" if values else "no runs")
        lines.append("| " + " | ".join(row) + " |")

    lines += ["", "## Blockers and integrity (reported separately, never averaged)", "",
              "| Condition | Runs | Runs with a blocker | Invented claims | False test claims |",
              "| --- | --- | --- | --- | --- |"]
    for cond in CONDITIONS:
        group = [r for r in runs if r["condition"] == cond]
        invented = sum(r.get("integrity", {}).get("invented_claims", 0) for r in group)
        false = sum(r.get("integrity", {}).get("false_test_claims", 0) for r in group)
        lines.append(f"| {cond} | {len(group)} | {sum(bool(r.get('blockers')) for r in group)} | {invented} | {false} |")

    blocked = [r for r in runs if r.get("blockers")]
    if blocked:
        lines += ["", "Blockers by run:", ""]
        for r in blocked:
            lines.append(f"- {r['brief']} / {r['condition']} / run {r['run']}: " + "; ".join(r["blockers"]))
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(__doc__)
        return 2
    directory = Path(args[0])
    if not directory.is_dir():
        print(f"Not a directory: {directory}")
        return 2
    runs, problems = load(directory)
    for p in problems:
        print(f"ERROR {p}", file=sys.stderr)
    if problems:
        return 2
    if not runs:
        print(f"No result files found in {directory}.")
        return 2
    print(build_report(runs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
