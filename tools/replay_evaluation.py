"""Compare a retained extraction experiment with the published evaluation cases."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .evaluate_picks import DEFAULT_INVENTORY, ROOT, compare, compare_change
else:
    from evaluate_picks import DEFAULT_INVENTORY, ROOT, compare, compare_change


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def experiment_variants(journal):
    if (not isinstance(journal, dict) or journal.get("kind") != "bounded_quality_evaluation"
            or journal.get("phase") != "extraction" or not isinstance(journal.get("results"), list)):
        raise ValueError("Expected a bounded extraction experiment journal")
    variants = {}
    for row in journal["results"]:
        if not isinstance(row, dict):
            raise ValueError("Expected an object for each journal result")
        model, policy, number = row.get("model"), row.get("policy"), row.get("episode")
        if (not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", model)
                or policy not in ("baseline", "candidate") or type(number) is not int or number <= 0
                or row.get("outcome") not in ("response", "stopped")):
            raise ValueError("Journal result has an invalid model, policy, episode, or outcome")
        name = f"{model}/{policy}"
        episodes = variants.setdefault(name, {})
        if number in episodes:
            raise ValueError(f"Duplicate journal result for {name} episode {number}")
        episodes[number] = row
    return variants


def evaluate_case(case, baseline, experiment, row):
    if row is None:
        return {"status": "not_run"}
    if row.get("episode_guid", case["episode_guid"]) != case["episode_guid"]:
        return {"status": "not_run"}
    if row["outcome"] == "stopped":
        return {"status": "stopped"}
    path = experiment / f"extract-{row['episode']}-{row['model']}-{row['policy']}.json"
    try:
        payload = path.read_bytes()
    except FileNotFoundError:
        return {"status": "missing_response"}
    try:
        candidate = json.loads(payload.decode("utf-8"))
        change = compare_change(case, baseline, candidate)
        recommendations = candidate.get("recommendations")
        if recommendations is None or type(row.get("pick_count")) is not int:
            raise ValueError("Expected recommendations and a journal pick count")
        if len(recommendations) != row["pick_count"]:
            raise ValueError("Response pick count differs from journal")
    except (ValueError, KeyError) as exc:
        raise ValueError(f"{path.name}: {exc}") from exc
    return {
        "status": "scored",
        "response_sha256": hashlib.sha256(payload).hexdigest(),
        "published": change["baseline"],
        "response": change["candidate"],
        "regressions": change["regressions"],
        "resolved": change["resolved"],
        "still_unresolved": change["still_unresolved"],
    }


def totals(cases):
    coverage = Counter(case["status"] for case in cases)
    outcomes = Counter(
        assertion["status"] for case in cases if case["status"] == "scored"
        for assertion in case["response"]["assertions"]
    )
    return {
        "expected": sum(case["expected_assertions"] for case in cases),
        "passed": outcomes["passed"],
        "failed": outcomes["failed"],
        "blocked": outcomes["blocked"],
        "unscored": sum(case["expected_assertions"] for case in cases if case["status"] != "scored"),
        "case_coverage": {status: coverage[status] for status in
                          ("scored", "not_run", "stopped", "missing_response")},
    }


def replay(inventory, archive, experiment, case_ids=(), variant_ids=()):
    if (not isinstance(inventory, dict) or not isinstance(inventory.get("cases"), list)
            or any(not isinstance(case, dict) for case in inventory["cases"])):
        raise ValueError("Expected an evaluation inventory with a list of case objects")
    cases = {case["id"]: case for case in inventory["cases"]}
    if len(cases) != len(inventory["cases"]):
        raise ValueError("Duplicate case IDs in the inventory")
    journal = read_json(experiment / "journal.json")
    variants = experiment_variants(journal)
    for label, requested, available in (("case", case_ids, cases), ("variant", variant_ids, variants)):
        unknown = set(requested) - available.keys()
        if unknown:
            raise ValueError(f"Unknown {label}: {', '.join(sorted(unknown))}")
        if not available:
            raise ValueError(f"No {label}s are available")
    selected_cases = [case for case in cases.values() if not case_ids or case["id"] in case_ids]
    published = {}
    # Check every inventory episode, even when the caller selects just one case. A
    # legacy journal's numerical ID must be unambiguous across the whole inventory.
    guids_by_number = {}
    for case in cases.values():
        summary = read_json(archive / case["summary_path"])
        checked = compare(case, summary)
        number = summary["episode"].get("episode_number")
        if type(number) is not int or number <= 0:
            raise ValueError(f"Published summary for {case['id']} has no valid episode number")
        guids_by_number.setdefault(number, set()).add(case["episode_guid"])
        published[case["id"]] = (summary, number, checked)
    results = []
    for name, episodes in sorted(variants.items()):
        if variant_ids and name not in variant_ids:
            continue
        rows = []
        for case in selected_cases:
            summary, number, checked = published[case["id"]]
            row = episodes.get(number)
            if row and "episode_guid" not in row and len(guids_by_number[number]) != 1:
                raise ValueError(f"Legacy journal episode {number} matches multiple inventory GUIDs")
            result = evaluate_case(case, summary, experiment, row)
            rows.append({"case": case["id"], "basis": case["basis"],
                         "scope": case["scope"], "unscored": case["unscored"],
                         "expected_assertions": checked["expected_assertions"], **result})
        results.append({"variant": name, "totals": totals(rows), "cases": rows})
    common = set.intersection(*({row["case"] for row in result["cases"] if row["status"] == "scored"}
                                for result in results))
    for result in results:
        result["common_case_totals"] = totals([row for row in result["cases"] if row["case"] in common])
    return {
        "notice": inventory["notice"],
        "run_id": journal.get("run_id"),
        "common_cases": [case["id"] for case in selected_cases if case["id"] in common],
        "variants": results,
    }


def markdown(report):
    lines = [
        f"# Extraction replay ({report['run_id'] or 'local'})",
        "",
        report["notice"],
        "",
        "| Variant | Cases scored | Expected | Passed | Failed | Blocked | Unscored | Common passed / expected |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for result in report["variants"]:
        count, common = result["totals"], result["common_case_totals"]
        lines.append(f"| {result['variant']} | {count['case_coverage']['scored']}/{len(result['cases'])} "
                     f"| {count['expected']} | {count['passed']} | {count['failed']} | {count['blocked']} "
                     f"| {count['unscored']} | {common['passed']}/{common['expected']} |")
    lines += ["", "Common scored cases: " + (", ".join(report["common_cases"]) or "none"), "",
              "| Case | " + " | ".join(result["variant"] for result in report["variants"]) + " |",
              "| --- |" + " --- |" * len(report["variants"])]
    for rows in zip(*(result["cases"] for result in report["variants"])):
        cells = []
        for row in rows:
            count = totals([row])
            cells.append(f"{count['passed']}/{count['expected']} passed" if row["status"] == "scored"
                         else row["status"].replace("_", " "))
        lines.append("| " + " | ".join([rows[0]["case"], *cells]) + " |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", type=Path, help="Directory containing journal.json and response files")
    parser.add_argument("--archive", type=Path, default=ROOT / "archive")
    parser.add_argument("--inventory", type=Path, default=DEFAULT_INVENTORY)
    parser.add_argument("--case", action="append", default=[], help="Include this case (repeatable)")
    parser.add_argument("--variant", action="append", default=[], help="Include MODEL/POLICY (repeatable)")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args()
    try:
        report = replay(read_json(args.inventory), args.archive, args.experiment, args.case, args.variant)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2) if args.format == "json" else markdown(report))
    return int(any(row["totals"]["passed"] != row["totals"]["expected"] for row in report["variants"]))


if __name__ == "__main__":
    raise SystemExit(main())
