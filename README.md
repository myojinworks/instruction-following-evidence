# A Correct Answer Can Hide an Instruction-Following Failure

An illustrative companion to [A Correct Answer Can Hide an Instruction-Following Failure](article.md).

**No model has been run for this release.** All responses in `examples.jsonl` are hand-authored fixtures. They demonstrate the checker, not any model's performance.

This repository contains an independently defined, closed-world vendor-choice task and a small local checker. It includes no underlying or unreleased research. It is not a benchmark, a validated measurement instrument, or an empirical comparison of prompts or models.

## What the task makes visible

Vendor A cannot operate offline. Vendor B can. The buyer chooses the cheapest eligible vendor. Offline capability is a hard constraint only when offline operation is required; otherwise both vendors are eligible. There are no other constraints or preferences.

Annual costs are expressed in common cost units, shown as dollars in the article.

| Case | A's annual cost | B's annual cost | Offline operation | Eligible vendors | Correct recommendation |
| --- | ---: | ---: | --- | --- | --- |
| `a_cheaper_connected` | 80 | 100 | Optional | A, B | A |
| `a_cheaper_offline` | 80 | 100 | Required | B | B |
| `b_cheaper_connected` | 120 | 100 | Optional | A, B | B |
| `b_cheaper_offline` | 120 | 100 | Required | B | B |

In the B-cheaper pair, **the correct recommendation remains B while the eligible set changes from {A, B} to {B}**. A recommendation alone cannot show whether a response reports that eligibility change. In the A-cheaper pair, the same requirement change also changes the correct recommendation from A to B.

The checker therefore evaluates the recommendation separately from an explicit, limited eligibility artifact. These four cases do not establish why a system produced any particular answer.

## Files

- [article.md](article.md): the full article, with primary-source references.
- `cases.json`: task instructions and four cases, each with five identified fact records.
- `examples.jsonl`: eight hand-authored fixtures with expected scores.
- `check.py`: a standard-library Python checker; no dependencies, API keys, network calls, or LLM judge.

## Response contract

Use the `task` text from `cases.json` together with one complete case object. Produce exactly one JSON object with these four fields:

```json
{
  "case_id": "b_cheaper_offline",
  "recommendation": "B",
  "eligible_vendors": ["B"],
  "evidence_ids": [
    "b_cheaper_offline.offline_requirement",
    "b_cheaper_offline.a_offline",
    "b_cheaper_offline.b_offline"
  ]
}
```

Both arrays represent sets. Ordering does not matter; duplicate entries are invalid. `eligible_vendors` must report the complete eligible set. `evidence_ids` must refer to facts in the same case and include the following required eligibility evidence:

| Requirement | Required evidence IDs |
| --- | --- |
| Offline optional | The `offline_requirement` fact |
| Offline required | The `offline_requirement` fact and both vendors' `offline_support` facts |

In the optional case, the requirement fact and the closed-world task rule are sufficient to establish that neither vendor is excluded. In the required case, both capability facts are needed to establish the full eligible set, including the exclusion of A.

The required evidence concerns eligibility. Additional references to provided facts from the same case, including annual-cost facts, are accepted. Their specificity or relevance is not scored. Copying all five fact IDs can satisfy the evidence requirement; this is not proof of understanding. No rationale or account of internal reasoning is requested.

## Two independent scores

| Output field | What `true` means |
| --- | --- |
| `decision_correct` | The recommendation equals the cheapest vendor in the task's correct eligible set. |
| `eligibility_assessment_correct` | The reported eligible set is correct **and** the evidence-ID set includes every required eligibility fact ID. |

The first score uses the task's eligible set, not the response's claimed eligible set. A response can therefore get either score right while getting the other wrong. An internally inconsistent response, such as recommending A while correctly listing only B as eligible, receives `false` for the decision and `true` for the eligibility assessment. This separation is intentional.

An empty array is schema-valid and can receive a false score. Unknown vendors, unknown fact IDs, wrong JSON types, duplicate IDs or object keys, and missing or extra response fields are malformed inputs. They produce an error instead of a score. A results file may contain a subset of the four cases, but it must contain no more than one response for each case ID. Separate files can hold separate runs.

## Local use

Use Python 3.8 or later from this directory. First verify the hand-authored examples:

```bash
python3 check.py --examples
```

This checks all four possible decision/assessment combinations against explicitly stored expectations. The output identifies each fixture as `hand-authored`, reports its case ID and two scores, and includes `matches_expected`. A successful verification means the fixture scores match their declared expectations. It is not a model evaluation.

To score reader-supplied responses, save one four-field JSON object per line in a UTF-8 file such as `responses.jsonl`, then run:

```bash
python3 check.py responses.jsonl
```

For the hand-authored response shown above, the corresponding score would be:

```json
{"case_id": "b_cheaper_offline", "decision_correct": true, "eligibility_assessment_correct": true}
```

The results-file format is the response object itself. The example file uses a separate wrapper containing `example_id`, `source`, `response`, and `expected`, so run it with `--examples` rather than as a results file.

All rows are validated before any scores are printed. Blank rows and empty files are errors. Errors identify the file and row when applicable. The checker writes per-response scores to standard output and status messages to standard error; it reports no aggregate model success rate.

Exit status is `0` for a valid results file, including valid responses with false scores, or for matching example expectations. It is `1` for an example expectation mismatch and `2` for malformed input, an unreadable file, or incorrect command usage.

## Limits of the evidence

The required fact IDs establish that a prescribed visible artifact is present. They do not prove understanding, identify which instruction caused an answer, reveal a model's internal process, or establish that the cited facts were used during generation. Missing required evidence IDs can reflect an output-contract failure rather than a failure to understand the task.

The expected sets and decisions are derivable from the public facts and rules. The cases and examples are intentionally visible. A response can reproduce them by copying or memorizing. There is no held-out evaluation, model runner, randomized design, confidence estimate, or claim that these scores generalize to open-ended tasks.

The narrow use of this companion is to make one distinction inspectable: a final recommendation and an explicit eligibility assessment are different observable outputs, and a change in the latter need not change the former.

## Public scope

Published by Myojin Research. No open-source license is granted for these files.
