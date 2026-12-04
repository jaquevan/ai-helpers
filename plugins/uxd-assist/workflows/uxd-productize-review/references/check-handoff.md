# Productize check handoff

Productize owns scope, approvals, synthesis, `run.md`, and the report. Use one
bounded handoff and result per selected check; retain each producer's native
artifacts and validation rules.

## Approved inputs

After Evaluate approval, give each producer only its check ID and options, the
agreed action and relevant states, target revision, approved method and tool
limits, and the specific authorized evidence below. Include evidence revision
or `Unknown`, and the base revision only for a diff claim.

- **Accessibility:** approved journey and states, matching preview and any
  separately approved supporting evidence or source-audit scope.
- **Requirements triage:** the user-confirmed criteria packet and prototype
  identity from [prepared requirements triage](requirements-triage.md).
- **PatternFly interaction fit:** confirmed PatternFly context, relevant
  interaction and version/variant, approved observation or source, and the
  applicable router and catalog guidance.
- **State coverage:** selected `state-coverage` dimension, changed source and
  only surrounding state-handling context needed for the agreed journey.
- **Destructive-action safety:** selected `destructive-action-safety`
  dimension, changed source and only surrounding action/safeguard context needed
  for the agreed journey.

Give a reviewer-accessible destination for that check's result or native run.
Do not pass unrelated findings, the whole conversation, credentials, or shared
`run.md`. Selection does not authorize additional source, browser, provider,
telemetry, editing, report, or publishing work; obtain any separate approvals.

## Execute and return

Run directly or, when useful and supported, delegate. Direct execution follows
the scope but is not technically isolated. A worker receives only its handoff,
may return a result or write only its own check artifact or native run, and must
not alter the prototype, other checks, shared record, or report. Delegate only
if the host can enforce the worker's approved read, tool and write boundaries;
otherwise execute directly. Inspect observed worker activity when available;
a trace is not a substitute for enforcement.

Return one bounded result per check:

- Check ID, selected option, attempted work, status and actual route.
- Actual producer and verified skill version or revision, or `Unknown`; whether
  new or supplied, not rerun. Distinguish a host following skill instructions,
  a native skill invocation, and a delegated result. An intended skill or
  guidance read is not execution; do not claim a native tool call without one.
- Any additional skills actually run for this check and each verified version
  or revision, or `Unknown`. Do not infer nested execution from a reference.
- Target and evidence revisions, scope, findings with evidence and guidance,
  coverage, uncertainty, limits and untested behavior. Source revision matching
  does not prove a matching runtime build.
- Attribute scope and context claims to their actual source. A user's assertion
  is supplied context, not independent confirmation by a workflow reference.
- Reopenable native result and supporting evidence, or full chat output for
  Productize to save. Report partial, missing or failed work as such.

Both source dimensions may be invoked together if both were approved, but
return their outcomes separately. A result should say another dimension was
not assessed in that result, not that it was unselected when it was approved
as a separate check. Requirements triage still needs its native canonical run,
validation, and `NOT_RUN` criterion verdicts.

## Validate and save

Productize verifies the selection, actual route, producer/version, scope and
revision against the invocation or reopened output. Open each result and
supporting source using links resolved from the saved document; check reviewer
access. A filename, claim, or read receipt alone does not prove a producer ran.
Keep unsupported claims unverified or blocked; do not silently rerun or widen.

Only Productize serially writes `run.md` and saves chat-only outputs under
`checks/<check-id>.md`. After separate Review approval, Productize alone writes
the report with attribution, evidence and limits; leave the record unchanged
until the reviewer states a next decision.
