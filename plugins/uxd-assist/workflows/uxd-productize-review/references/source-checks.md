# Source check handoff

Use `uxd-evaluate-code-heuristics` for the selected `state-coverage` and/or
`destructive-action-safety` dimensions only. Open the skill and its evaluation
rubric; reading the rubric alone does not mean the skill ran.

1. Confirm the changed journey, target source revision, and readable changed
   files or diff. Claim diff coverage only with reviewed base and head. Read
   relevant authorized parent, wrapper, handler, or mocked-state context when
   needed; if inaccessible, mark that portion unverified rather than inventing
   a missing safeguard. No runtime inspection is implied.
2. After Evaluate approval, use the [bounded handoff](check-handoff.md) and
   invoke the skill with exactly the selected dimension IDs and scoped source.
   Do not run the skill's content or accessibility dimensions. Do not run the
   other source check unless selected. If both source checks were approved,
   they may share one invocation, but return and record each outcome separately.
3. Link the actual skill output, source file and line, and rubric beside each
   finding. Use clickable relative Markdown links from the saved check to the
   source and rubric actually opened. Record producer/version, selection,
   revision and limits in `run.md`. Save chat-only output as
   `checks/state-coverage.md` and/or `checks/destructive-action-safety.md`.
   In each result, use a `## Findings` section and one `### <finding ID> — <title>`
   section per finding, with its own source-line and rubric links. If there are
   no findings, say why and what remains unverified.
   Reopen the links before completion and check reviewer access; unresolved
   evidence does not support completion.
   For example, if `checks/catalog.tsx` and `artifacts/KEY/productize/run/`
   share the output workspace root, the check file under that run's `checks/`
   links to the source as `../../../../../checks/catalog.tsx`. Resolve each
   link from the document that contains it; do not link to another checkout.
   Put the clickable source link and line **in each finding**, not only in a
   header, for example:
   `[catalog.tsx, line 7](../../../../../checks/catalog.tsx#L7)`.
4. Block a check when required source or producer is unavailable. If no
   relevant signal exists, report not applicable. If context is insufficient,
   say what remains unverified; never turn `[]` into a pass, runtime
   verification, or whole-prototype coverage. Do not flag a state handled by a
   parent or require confirmation for low-risk, easily reversible actions.

Use `Matching source revision` only when verified. Without a separately
verified preview, never label source evidence `Matching build` or claim runtime
coverage. When preparing supplied local source evidence with
`scripts/prepare_evidence.py`, pass `--evidence-kind source`.
