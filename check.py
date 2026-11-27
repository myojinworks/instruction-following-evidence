#!/usr/bin/env python3
"""Score a prescribed public JSON artifact; make no model or network calls."""

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path


VENDORS = frozenset({"A", "B"})
RESPONSE_FIELDS = {"case_id", "recommendation", "eligible_vendors", "evidence_ids"}
SCORE_FIELDS = {"decision_correct", "eligibility_assessment_correct"}
HERE = Path(__file__).resolve().parent


class InputError(ValueError):
    """An input cannot be scored under this task's response contract."""


def require(condition, message):
    if not condition:
        raise InputError(message)


def exact_fields(value, fields, label):
    require(type(value) is dict, f"{label} must be an object")
    missing, extra = fields - value.keys(), value.keys() - fields
    require(not missing and not extra,
            f"{label} fields: missing={sorted(missing)}, extra={sorted(extra)}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise InputError(f"nonstandard JSON number: {value}")


def parse_json(text, location):
    try:
        return json.loads(text, object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except (json.JSONDecodeError, InputError) as exc:
        raise InputError(f"{location}: {exc}") from exc


def nonempty_string(value, label):
    require(type(value) is str and bool(value.strip()),
            f"{label} must be a nonempty string")


def unique_strings(value, label):
    require(type(value) is list, f"{label} must be an array")
    for item in value:
        nonempty_string(item, f"{label} item")
    require(len(value) == len(set(value)), f"{label} contains duplicate IDs")
    return frozenset(value)


@dataclass(frozen=True)
class Case:
    fact_ids: frozenset
    recommendation: str
    eligible_vendors: frozenset
    evidence_ids: frozenset


def load_cases(path):
    data = parse_json(path.read_text(encoding="utf-8"), str(path))
    exact_fields(data, {"format_version", "task", "cases"}, "case file")
    require(type(data["format_version"]) is int and data["format_version"] == 1,
            "format_version must be the integer 1")
    nonempty_string(data["task"], "task")
    require(type(data["cases"]) is list and bool(data["cases"]),
            "cases must be a nonempty array")
    cases, all_fact_ids = {}, set()
    for raw_case in data["cases"]:
        exact_fields(raw_case, {"case_id", "facts"}, "case")
        case_id = raw_case["case_id"]
        nonempty_string(case_id, "case_id")
        require(case_id not in cases, f"duplicate case_id: {case_id!r}")
        require(type(raw_case["facts"]) is list, f"{case_id}: facts must be an array")
        facts = {}
        for fact in raw_case["facts"]:
            require(type(fact) is dict, f"{case_id}: fact must be an object")
            kind = fact.get("kind")
            require(type(kind) is str and kind in {
                "offline_requirement", "offline_support", "annual_cost"
            }, f"{case_id}: unknown fact kind: {kind!r}")
            fields = {"id", "kind", "value"}
            if kind != "offline_requirement":
                fields.add("vendor")
            exact_fields(fact, fields, f"{case_id} fact")
            fact_id = fact["id"]
            nonempty_string(fact_id, "fact id")
            require(fact_id not in all_fact_ids, f"duplicate fact id: {fact_id!r}")
            all_fact_ids.add(fact_id)
            vendor = fact.get("vendor")
            if kind != "offline_requirement":
                require(type(vendor) is str and vendor in VENDORS,
                        f"{fact_id}: vendor must be A or B")
            value = fact["value"]
            if kind == "offline_requirement":
                require(type(value) is str and value in {"optional", "required"},
                        f"{fact_id}: requirement must be optional or required")
            elif kind == "offline_support":
                require(type(value) is bool, f"{fact_id}: offline_support must be boolean")
            else:
                require(type(value) is int and value > 0,
                        f"{fact_id}: annual_cost must be a positive integer")
            key = (kind, vendor)
            require(key not in facts, f"{case_id}: duplicate fact for {key!r}")
            facts[key] = fact
        required_keys = {("offline_requirement", None)} | {
            (kind, vendor) for kind in ("offline_support", "annual_cost")
            for vendor in VENDORS
        }
        require(facts.keys() == required_keys,
                f"{case_id}: provide one requirement, two capabilities, and two costs")
        requirement = facts[("offline_requirement", None)]
        offline_required = requirement["value"] == "required"
        eligible = frozenset(v for v in VENDORS
                             if not offline_required or facts[("offline_support", v)]["value"])
        require(bool(eligible), f"{case_id}: this task requires an eligible vendor")
        minimum_cost = min(facts[("annual_cost", v)]["value"] for v in eligible)
        winners = [v for v in eligible if facts[("annual_cost", v)]["value"] == minimum_cost]
        require(len(winners) == 1, f"{case_id}: this task does not define a cost tie-breaker")
        evidence = {requirement["id"]}
        if offline_required:
            evidence.update(facts[("offline_support", v)]["id"] for v in VENDORS)
        cases[case_id] = Case(
            fact_ids=frozenset(f["id"] for f in facts.values()),
            recommendation=winners[0],
            eligible_vendors=eligible,
            evidence_ids=frozenset(evidence),
        )
    return cases


def score_response(response, cases):
    exact_fields(response, RESPONSE_FIELDS, "response")
    case_id = response["case_id"]
    nonempty_string(case_id, "case_id")
    require(case_id in cases, f"unknown case_id: {case_id!r}")
    case = cases[case_id]
    recommendation = response["recommendation"]
    require(type(recommendation) is str and recommendation in VENDORS,
            "recommendation must be A or B")
    eligible = unique_strings(response["eligible_vendors"], "eligible_vendors")
    require(eligible <= VENDORS, "eligible_vendors contains an unknown vendor ID")
    evidence = unique_strings(response["evidence_ids"], "evidence_ids")
    require(evidence <= case.fact_ids, "evidence_ids contains an ID not provided in this case")
    return {
        "case_id": case_id,
        "decision_correct": recommendation == case.recommendation,
        "eligibility_assessment_correct": (
            eligible == case.eligible_vendors and case.evidence_ids <= evidence
        ),
    }


def read_rows(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    require(bool(lines), f"{path}: file is empty")
    rows = []
    for number, line in enumerate(lines, 1):
        require(bool(line.strip()), f"{path}:{number}: blank rows are not allowed")
        rows.append((number, parse_json(line, f"{path}:{number}")))
    return rows


def evaluate_file(path, cases, examples=False):
    outputs, seen = [], set()
    for number, row in read_rows(path):
        try:
            if examples:
                exact_fields(row, {"example_id", "source", "response", "expected"}, "example")
                example_id = row["example_id"]
                nonempty_string(example_id, "example_id")
                require(example_id not in seen, f"duplicate example_id: {example_id!r}")
                seen.add(example_id)
                require(row["source"] == "hand-authored", "example source must be hand-authored")
                exact_fields(row["expected"], SCORE_FIELDS, "expected scores")
                require(all(type(value) is bool for value in row["expected"].values()),
                        "expected scores must be booleans")
                scores = score_response(row["response"], cases)
                scores = {"example_id": example_id, "source": "hand-authored", **scores,
                          "matches_expected": all(scores[key] == row["expected"][key]
                                                  for key in SCORE_FIELDS)}
            else:
                scores = score_response(row, cases)
                case_id = scores["case_id"]
                require(case_id not in seen, f"duplicate response case_id: {case_id!r}")
                seen.add(case_id)
            outputs.append(scores)
        except InputError as exc:
            raise InputError(f"{path}:{number}: {exc}") from exc
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", nargs="?", type=Path,
                        help="JSONL with one four-field response per supplied case")
    parser.add_argument("--examples", action="store_true",
                        help="verify the expected scores of hand-authored fixtures")
    args = parser.parse_args()
    if args.examples == (args.responses is not None):
        parser.error("choose either --examples or a response JSONL path")
    try:
        cases = load_cases(HERE / "cases.json")
        path = HERE / "examples.jsonl" if args.examples else args.responses
        outputs = evaluate_file(path, cases, examples=args.examples)
    except (InputError, OSError, UnicodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    # Validate the whole input before printing any scores.
    for output in outputs:
        print(json.dumps(output, sort_keys=True))
    if args.examples:
        matches = all(output["matches_expected"] for output in outputs)
        print(f"{'Verified' if matches else 'Mismatch in'} {len(outputs)} hand-authored fixtures. "
              "No model outputs were evaluated.", file=sys.stderr)
        return 0 if matches else 1
    print(f"Scored {len(outputs)} supplied responses out of {len(cases)} available cases.",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
