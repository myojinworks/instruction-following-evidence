# A Correct Answer Can Hide an Instruction-Following Failure

*A small, checkable example for separating task success, delivered analysis, and the effect of a prompt.*

*By Myojin Research. This article and its companion example were developed with AI assistance. All example responses are hand-authored illustrations; no model experiment is reported.*

An AI assistant recommends vendor B. You add an instruction asking it to report which vendors satisfy the workload requirements, identify the supporting facts, and recommend the least expensive eligible one. It recommends B again.

On a score that measures the final recommendation, nothing has changed. That observation is useful. It does not establish whether the requested check was carried out, whether it was omitted, or whether it produced a valid assessment that left the recommendation unchanged.

This distinction matters when a prompt comparison becomes an explanation of how a system reasons. A controlled comparison can tell us whether an instruction improved a measured outcome. An external check can establish whether the requested assessment was delivered correctly. Showing that this assessment caused the improvement is a further claim, requiring additional evidence.

The example below makes that difference visible without asking a model to reveal its internal reasoning.

## When the right choice hides the wrong assessment

Consider a deliberately small procurement task. There are two vendors, and all relevant facts are supplied. Vendor A requires an internet connection. Vendor B supports offline operation. Both meet every other requirement. The decision rule is to choose the least expensive eligible vendor.

Initially, A costs $120 per year and B costs $100. The workload permits internet-dependent service, so both vendors are eligible. B is the correct choice.

Now change one requirement: the service must continue operating during an internet outage. A becomes ineligible. B remains the correct choice.

The recommendation has stayed the same, but the eligible set has changed from **{A, B} to {B}**.

An assistant that recommends B while continuing to describe both vendors as eligible has a correct final choice and an incorrect assessment. An assistant that excludes A and recommends B has both right. Recommendation accuracy alone cannot distinguish those responses.

The reverse combination is also possible. An assistant can correctly identify B as the only eligible vendor, then mistakenly recommend A. The delivered assessment is correct even though the final decision fails.

Those are independently checkable properties of the response. Neither is a direct observation of the computation that produced it.

To see when the assessment can affect the choice, lower A's annual price to $80 while leaving B at $100. In the connected workload, A should now win. When offline operation is mandatory, B should win.

| Annual costs | Offline operation required? | Eligible vendors | Correct recommendation |
|---|---|---|---|
| A: $120; B: $100 | No | A, B | B |
| A: $120; B: $100 | Yes | B | B |
| A: $80; B: $100 | No | A, B | A |
| A: $80; B: $100 | Yes | B | B |

These four cases distinguish two relationships: a change in eligibility that leaves the answer unchanged, and a change in eligibility that changes the answer. They also expose a trivial shortcut: always recommending B would get three of the four choices right while failing the cheaper-A connected case.

That fraction follows from the constructed cases. It is not a measured model result or a meaningful estimate of real-world procurement performance.

## Score the work that the instruction asks for

For this task, a short response can contain the recommendation, the eligible vendors, and references to the supplied facts supporting eligibility. There is no need to ask for a detailed narrative of private thought.

The companion checker keeps two scores separate:

- **Decision correctness:** Is the recommended vendor the least expensive eligible one?
- **Visible assessment correctness:** Does the returned eligible set match the workload, with the required supporting fact references?

The second score is deliberately narrow. It checks a small delivered artifact against a stated rule. It does not establish that the model considered every relevant factor, relied on the cited evidence internally, or used the assessment to generate the recommendation. A response can match this format by memorization or other shortcuts.

Even with that limit, separating the scores preserves information that a single accuracy number discards.

| Decision | Visible assessment | What the response establishes |
|---|---|---|
| Correct | Correct | Both requested artifacts satisfy this task's checks |
| Correct | Incorrect | The final choice conceals an assessment error |
| Incorrect | Correct | A valid assessment coexists with a decision error |
| Incorrect | Incorrect | Both delivered artifacts fail their checks |

An evaluator who calls every correct answer “successful instruction following” merges the first two rows. Treating every wrong answer as a failure of the delivered assessment merges the last two. Both lose a distinction that is available in the response itself.

The same logic applies to a requested counterexample. A valid counterexample must satisfy the stated premises and violate the proposed conclusion. “I checked for counterexamples” does not supply one. Conversely, a valid counterexample can remain valid even if a later paragraph draws the wrong practical conclusion from it.

## Existing research already provides parts of this approach

[IFEval, introduced by Zhou and colleagues in 2023](https://arxiv.org/abs/2311.07911), evaluates instructions with verifiable output conditions, such as length and keyword requirements. It provides a useful precedent: state the condition and check the response against it. The vendor example applies that idea to a small analytical artifact whose correctness can also be determined externally.

[CheckList, introduced by Ribeiro and colleagues in 2020](https://aclanthology.org/2020.acl-main.442/), develops behavioral tests beyond aggregate accuracy, including changes that should preserve an output and changes that should affect it. The paired vendor cases adapt that established testing logic. They do not introduce a new general theory of evaluation.

Separating nearby capabilities also matters for instruction priority. [OpenAI's IH-Challenge work](https://openai.com/index/instruction-hierarchy-challenge/) identifies a confound: a model may appear to fail at resolving instruction hierarchy because the instructions themselves are too difficult to follow. Its design uses simple, programmatically gradable instructions to help isolate the intended target. Hierarchy and analytical assessment are different targets, but the evaluation concern is related: a score should not silently stand for a capability it cannot identify.

There is a further limit when explanations are used as evidence of mechanism. [Lanham and colleagues](https://www.anthropic.com/research/measuring-faithfulness-in-chain-of-thought-reasoning) studied how answers change when reasoning text is modified. [Anthropic's 2025 study of reasoning models](https://www.anthropic.com/research/reasoning-models-dont-say-think) examined paired questions with and without hints and found that influential hints could go unacknowledged in the visible reasoning. These findings support caution about treating a plausible explanation as a complete causal account of an answer. They do not imply that all explanations are useless or that every current model behaves the same way.

## An instruction can be useful before its mechanism is known

It would be a mistake to require proof of internal execution before allowing any conclusion about a prompt's usefulness.

If a well-controlled comparison shows that adding an instruction improves the relevant task score under the tested conditions, that is evidence about the instruction's effect on that score. It can justify an engineering decision even when the internal route remains unknown.

The additional claim is where care is needed. Suppose both recommendation accuracy and visible assessment correctness improve. That does not, by itself, establish that the improved assessments caused the improved recommendations. Both changes could result from another effect of the instruction. Isolating the proposed causal route would require additional interventions or a suitable causal design.

A null result also has a limited meaning. If recommendations do not improve, the instruction may offer no benefit for that outcome on those tasks. It is still possible that the visible assessments improved, that the baseline already solved the decisions, or that the tasks rarely made the check consequential. Sampling variation and uncertainty also matter: a small observed difference should not automatically be treated as a stable effect.

This is a reason to qualify the explanation, not a reason to dismiss the outcome measurement.

## The evaluation prompt is part of the intervention

There is a practical complication. Asking a model to return an eligible-vendor set can itself change how it approaches the task.

If that response format is added only to the experimental condition, the comparison changes both the analytical instruction and the reporting requirement. Any improvement belongs to that combined change. If the format is required in both conditions, the comparison measures the additional instruction's effect in a setting where both prompts already request an assessment artifact.

Neither design is automatically wrong. They answer different questions. A production prompt that returns only a vendor name may also need its own evaluation, because adding a report for measurement changes the product being tested.

For a real comparison, the report should therefore preserve the exact prompts, model version, relevant settings, task cases, grading rule, and sampling procedure. Decision and assessment scores should remain separate, with their joint outcomes available. If multiple samples come from the same case, uncertainty estimates should respect that grouping. Label changes and irrelevant details can provide additional checks against simple shortcuts.

The four public cases here are too small and too exposed to support a model ranking. Their purpose is to let a reader inspect the measurement distinction before investing in a larger evaluation.

## A public example that can be inspected

The companion repository contains the four cases, hand-authored responses illustrating all four score combinations, and a dependency-free Python checker. The example command checks those fixtures against their declared expected scores. It does not call a model or report experimental performance.

The checker accepts a deliberately restricted JSON format. Its evidence references concern eligibility, not the cause of the final answer. A different valid representation would need an appropriately revised grader. This keeps the code's claim small enough to inspect.

The useful engineering question is what a failure makes possible to fix. A missing or invalid assessment points to a different delivered-work problem from a correct assessment followed by a wrong recommendation. A positive prompt effect answers a further question about the tested intervention. An internal causal explanation remains a separate claim.

An unchanged answer can contain a meaningful change in the work. A correct answer can also conceal work that was never delivered correctly. Keeping those possibilities visible gives an evaluation a more precise object—and gives the next engineering decision a firmer basis.

---

### References

- Zhou et al. (2023). [Instruction-Following Evaluation for Large Language Models](https://arxiv.org/abs/2311.07911).
- Ribeiro et al. (2020). [Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://aclanthology.org/2020.acl-main.442/).
- Guo et al. (2026). [IH-Challenge: A Training Dataset to Improve Instruction Hierarchy on Frontier LLMs](https://arxiv.org/abs/2603.10521).
- Lanham et al. (2023). [Measuring Faithfulness in Chain-of-Thought Reasoning](https://arxiv.org/abs/2307.13702).
- Chen et al. (2025). [Reasoning Models Don't Always Say What They Think](https://arxiv.org/abs/2505.05410).

*Myojin Research. The public example is an independent illustration of evaluation design. It makes no performance claim about a particular model or unpublished research method.*
