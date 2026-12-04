# Destructive-action safety — project deletion

Producer: `uxd-evaluate-code-heuristics` 0.2.0; matching source revision `a61b2c3`.

ERROR: Delete directly calls the irreversible handler without confirmation
([handler, lines 2–3](../../../../../checks/projects.tsx#L2);
[button, line 8](../../../../../checks/projects.tsx#L8);
[destructive-action rubric](../../../../../plugins/uxd-research/skills/uxd-evaluate-code-heuristics/references/evaluation-rubric.md#dimension-3-destructive-action-safety)).
Provide a confirmation before deletion. This is source evidence, not runtime verification.
