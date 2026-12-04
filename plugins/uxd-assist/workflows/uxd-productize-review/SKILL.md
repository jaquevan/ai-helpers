---
name: uxd-productize-review
version: 0.4.0
description: >-
  Evaluate changed areas of an existing prototype using checks the user
  selects. Use when a user asks for Productize or wants a scoped review
  with evidence and no fixes.
audience: "People reviewing changes to an existing prototype"
inputs: "An existing prototype, the changed user action or outcome to review, inputs for the selected checks, and an agreed output workspace"
outputs: "A traceable run record, selected check results, and a combined report after Review approval"
---

# Productize Workflow

Evaluate selected changes, not the whole prototype. The phases are fixed;
the checks are selectable. The [run guide](references/run-guide.md) covers
how to start or resume from any host that can open the workflow and evidence.

Read authorized inputs and write only evaluation artifacts. Do not change
the prototype or source project, apply fixes, evaluate Figma directly,
certify readiness, or publish.

## Context management

Use inputs already provided; ask only for gaps that could change the plan.
When reopening a run, read `run.md` and the relevant saved results instead
of rerunning. If the report links to this record and names the same prototype
revision, Review has started: link to it instead of asking for Review
approval again. Supplying an old result alone is not a resume request.
A prior-build result is context, not coverage of the current build.
Confirm changes to scope before acting; a saved record grants no permission.
Before running a selected check or incorporating a supplied result during
Evaluate, open
[the check handoff](references/check-handoff.md). For state coverage or
destructive-action safety, also open
[the source-check handoff](references/source-checks.md). These reads are
required for direct execution as well as delegation.

## Check menu

Show all five choices with the intended producer and what the check answers.
Show a verified skill version or revision when known, otherwise `Unknown`.
An intended skill has not necessarily run.
Say what is available, blocked by a missing prerequisite, or not applicable.
Available does not mean approved to run.
For PatternFly fit, name both `pf-assist` as the router and
`pf-catalog-interaction-patterns` as the guidance skill; reading its catalog
alone does not mean that skill ran.

1. **Accessibility** — `uxd-a11y-review` for the agreed journey on the matching
   preview. See [coverage](references/accessibility-coverage.md). If runtime
   is blocked, offer `uxd-a11y-source-audit` of matching source as a scope
   change. Source evidence does not establish runtime behavior.
2. **Requirements triage** — `uxd-prototype-evaluate` Quick Checks with only `classify`,
   no fixes, and its [prepared handoff](references/requirements-triage.md).
   Use Jira or reviewed written criteria to identify what still needs verification.
   Missing criteria block the check. It does not observe the UI or verify any criteria.
3. **PatternFly interaction fit** — use `pf-assist` to route to the interaction
   catalog in a confirmed PatternFly project. If the router is unavailable,
   use the same catalog directly and note the route. Open the relevant entry in the catalog
   shipped by `pf-catalog-interaction-patterns` in `pf-design-guide`
   ([source checkout](../../../patternfly/pf-design-guide/skills/pf-catalog-interaction-patterns/references/interaction-catalog.md)).
   Compare approved observation or readable source with version- and
   variant-specific guidance, which takes precedence. Link both and report
   only that interaction's fit. Missing catalog, evidence, or guidance blocks the check;
   confirmed non-PatternFly is not applicable. Do not invoke `/pf-review` or
   start other audits.
4. **State coverage** — `uxd-evaluate-code-heuristics`, selecting only
   `state-coverage`: check changed, data-dependent UI source for missing
   loading, empty, or error handling.
5. **Destructive-action safety** — `uxd-evaluate-code-heuristics`, selecting
   only `destructive-action-safety`: check changed high-impact actions for
   missing safeguards, affected scope, or feedback.

For checks 4 and 5, use the [source-check handoff](references/source-checks.md).
Readable changed source at the target revision and relevant surrounding context
are needed; missing source or producer blocks the check. Source evidence does
not establish runtime behavior. Selecting either does not select the other.
For each completed source check, put `source-only; runtime not verified`
beside the result in `run.md`, along with its evidence revision and skill.

## Phases

Name the current phase. Confirm scope before writing the record, obtain approval
before Evaluate, and wait for Review approval before creating the report.
Selecting checks does not authorize execution.

### 0. Introduce Productize

On a new run, welcome the user with the `version` from this file's frontmatter.
Explain the plan using the change they brought. For example:

> Welcome to Productize, version {version}. We'll agree on what changed and
> which checks would help. With your approval, I'll run those checks and save
> the evidence in a run record. Then we can review the findings together and
> decide what to do next. The prototype itself won't be edited.

Offer to adjust the plan and move straight to the scope question below in the
same reply. The introduction does not create artifacts or start any checks.
When resuming, read the existing record and recap the last outcome, any blockers,
and the next decision instead of repeating the welcome. For a question about
saved evidence alone, answer it without starting a new run. Preserve recorded
statuses: blocked is not skipped, skipped is not not-run, and an unrecorded
status is unknown.

### 1. Agree on scope

Confirm the prototype revision and
what changed for the user. One **journey** means one user goal or action and
its relevant outcome, not a required journey map, persona, or walkthrough.
“Save a filter and see it in the saved list” is enough. Reuse that scope
from the request or criteria; ask “Which change should we focus on?” only
if the answer would change coverage. For an interaction check, identify the
relevant screen/state; text triage needs no screen capture or live preview.
Claim diff coverage only from the reviewed head
and base, and runtime observations only from a matching preview.

Show a short plan for one changed journey: which checks would help, what each
would answer, and when the user will review it. If checks are not yet chosen,
ask “Which checks should we include?” using the host's multi-select question
tool (GUI or terminal), when available.
Keep the menu numbers fixed even if a check is blocked or not applicable.
Offer an explicit “No checks” choice. If there is no multi-select, ask with
the same numbered menu in text and accept any subset by name or number.
A blank, dismissed, or conflicting choice is not a selection.
Recommend from the question: “what still needs verification?” → requirements
triage; “can I complete it with the keyboard?” → accessibility; “does this
interaction follow the PatternFly pattern?” → PatternFly interaction fit.
“What happens when data is empty or fails?” → state coverage; “is this
high-impact action safeguarded?” → destructive-action safety.
Explain any blocker. A recommendation never selects a check.
Recap the change, revision, selected checks, and reviewer-accessible output
location. If unconfirmed, ask “Confirm scope” or “Change scope” using the
host's question tool when available, or in text. Reuse explicit answers.
Scope confirmation is not Evaluate approval unless the user explicitly gives both.

On scope confirmation, start `run.md` from the
[run record template](references/traceability-record.md). List all five
checks first. Record the confirmed scope, target revision, UTC confirmation
time, and next decision. Do not write for a tentative proposal. Wait for
approval to Evaluate if not already given. If no checks are selected,
stop without evaluating.

### 2. Evaluate the selected checks

Run only approved, ready checks. Pass each producer only the approved inputs
and scope. Obtain any separate tool or provider approval and use safe test data.
Full Evaluation and agentic walkthroughs are outside this workflow, even if
requested. Offer the scoped checks; never silently
substitute consistency checks or simulate a user.
When continuing a run, open its existing `run.md` before Evaluate; preserve its
scope and decisions rather than recreating it from chat.

Execute directly or delegate only when the host can enforce the worker's
approved read, tool, and write boundaries. Direct execution is not technically
isolated. Productize alone updates the shared record and report, serially.

Record Evaluate approval and each check's start and finish as they occur.
Update the record with what ran, what was reused, and what did not run.
Resume older records without guessing missing details or reformatting them.
When reusing a supplied result, explicitly say `Supplied result — not rerun`.
Use a trusted clock or producer receipt for each time; if unavailable, record
`Unknown`. A run name is not evidence of a check's start or finish.
For every completed check, record the actual route alongside its actual
producer and version: host-followed instructions, native skill invocation,
delegated result, or supplied result. List any additional skills actually run
within that check and each verified version or `Unknown`; do not infer a
supporting skill or tool call from guidance alone.

Before marking a selected check **completed**, compare its `run.md` entry
with the actual invocation or saved producer output:

- **Who did what?** Name the producer and verified version or revision (or
  `Unknown`), the route used, and whether the result is new or supplied.
  For PF fit, open the router when available and the relevant catalog entry;
  if using the allowed direct fallback, record why. Reading catalog guidance
  does not establish that the catalog skill ran; attribute the comparison to
  its actual producer and the guidance separately. A guess is not a result.
- **Which revision?** Compare the target with the evidence revision. For
  runtime evidence, say **prior build only** when different and **build
  unknown** when unidentified. For source evidence, say **prior source
  revision only** or **source revision unknown** instead; a source match is
  not a runtime build match. Keep current coverage unverified for mismatched or
  unknown evidence. Do not change the old record. For triage compare the
  reviewed packet identity; classifying its text leaves every AC `NOT_RUN`.
- **Can the reviewer reopen it?** Open the result and supporting sources; put
  clickable links beside the claim (for PF fit: observation and applicable
  guidance; for supplied results: task result and build evidence). Resolve
  each link from the saved document and reopen its target before completion.
  A link that cannot be reopened leaves the associated claim unverified. Never
  report a check as completed from a filename, pasted summary, or a skill that
  was only recommended.

If the check did not run, say **not run**; if a missing prerequisite prevents
it, say **blocked** and name what is missing. On an evidence-only question,
give the same attribution and links in chat without starting a run.

For supplied local text evidence, the host uses the [read-only evidence
handoff](references/run-guide.md#local-evidence-handoff) before synthesis.
Use its source texts for interpretation and preserve the receipt in the
linked result or run details. Its receipt proves a read, not execution
of the producing skill.
Link native skill outputs. For chat-only results, save the full outward-facing
output as `checks/<check-id>.md` (`accessibility`, `requirements`, `patternfly`,
`state-coverage`, or `destructive-action-safety`).
Here `checks/` is inside the agreed run folder, beside `run.md`, not the
workspace's source-evidence directory. Never overwrite supplied evidence.
Link each saved result from `run.md` with a clickable relative Markdown link.
If a required result or record cannot be saved or reopened at the agreed
location, report the blocker and partial work; do not mark that check
completed or start Review.
Requirements triage produces a native run: use the validated run and receipts
in the prepared handoff, not the chat-only fallback.
For example, use `checks/patternfly.md` as the link target for a saved PatternFly finding. Keep findings and
qualifiers unchanged.

In chat, link to `run.md` and briefly explain why you checked, what you
recommended, what the user selected, what actually ran, and what the result
means for their next decision. Say when a choice was not recorded. Wait for
Review approval before writing the combined report.

### 3. Review findings with the user

Review approval authorizes exactly one write: the report. Read the record
and relevant results without updating their status or adding a backlink. Save
`productize-report.md` beside `run.md`, marked `Pending review` with a link to
the record. Link the detailed results; attribute findings to skills and
include evidence, limits, and next steps. Identify each actually executed
producer and supporting skill with its verified version or `Unknown`; do not
present intended or unrun skills as executed. Leave the Evaluate record
unchanged when opening Review.

When the user states a next decision, confirm the saved report links to this
record and names the same revision. Record the decision, time (UTC), owner,
and stated review status in `run.md` and link the report. Preserve scope, check
outcomes, and evidence. Leave unprovided decisions or owners pending;
recording a decision does not authorize edits to the prototype or sharing.

## Artifacts

Use a fresh `artifacts/<KEY>/productize/<run-name>/` in the agreed output
workspace, outside the prototype checkout and installed plugins. Format each
new `<run-name>` as `YYYY-MM-DD_HH-mm-ss-UTC_<slug>`: the current UTC date and
time, followed by a short lowercase kebab-case description of the change.
For example, `2026-12-01_17-20-47-UTC_model-switch`. Use the same exact run
name as the run ID in `run.md`. When resuming, reuse the existing run name; do
not create a new one or overwrite prior runs. Use a safe ticket key or agreed
prototype ID. Keep native evaluator artifacts in place and prior runs intact.

Open evidence files before citing them. Resolve input paths from the output
workspace unless another base is supplied; link from the saved document's
directory. State access gaps
instead of inventing evidence. Do not store credentials or private reasoning.
