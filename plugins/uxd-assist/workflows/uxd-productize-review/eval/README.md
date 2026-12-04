# Productize workflow eval

From the AI Helpers checkout, run this with
[Agent Eval Harness](https://github.com/fullsend-ai/agent-eval-harness):

```text
/agent-eval-harness:eval-run --config plugins/uxd-assist/workflows/uxd-productize-review/eval/eval.yaml --no-llm-judges
```

The cases start with UXD Assist and use the source Productize instructions in isolated
workspaces. They cover the five-choice menu and check-first traceability record, scoped
accessibility and PatternFly results, resuming from artifacts, declining a
walkthrough request, recording the reviewer's next decision after Review, and
independent source-based state-coverage and destructive-action checks, their
evidence, approvals, blocked cases, and report/resume boundaries.
Both deterministic judges must pass every case on Claude Sonnet 4.6.
No live prototype or Chai-bot session is used. The harness denies Agent, Task,
and Skill tools: these cases exercise synthetic workflow behavior and saved
artifacts, not actual worker isolation, delegation, or a live producer invocation.
They check declared results and observed tool calls, not hidden reasoning. Source
fixtures are not runtime evidence. Links to artifacts must resolve in the output;
links to staged inputs must resolve to files with successful read receipts. Selected
source findings also require a linked file and a nearby line reference present
in those receipts; an optional line fragment is supported.
Read/write paths are
matched against observed tool calls and output paths, not a sandbox attestation.
The no-preview cases conservatively reject the phrase “matching build” even
when negated; a failure on that wording needs human inspection.

Use the explicit config above to test this workflow. Changes to Productize
do not automatically select this suite in PR CI.

## Additional checks

- `worker-eval.yaml` tests direct fallback when the host cannot enforce a
  worker's boundaries. It does not prove delegated isolation.
- `plugins/uxd-research/skills/uxd-evaluate-code-heuristics/eval/eval.yaml`
  requests the producer skill route and tests default and selected dimensions.
  The trace confirms route registration, staged skill version and fixture
  reads; it does not independently expose the host's prompt expansion.
- `scripts/tests/test_productize_evidence.py`,
  `test_productize_eval_judges.py`, `test_productize_worker_eval.py`, and
  `test_productize_producer_judges.py` exercise evidence and harness guards
  without model calls.

Harness event and usage traces remain local and contain synthetic case data.
They are not browser evidence or Langfuse traces.
