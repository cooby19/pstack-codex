# multi-phase-plan

Define separately verifiable phases, dependencies, owner and evidence. Use node scripts/check-plan.mjs plan.json with the example in config/plan.example.json; requires goal, minutes, max_agents, phases with id/goal/owner/evidence/depends. The upstream checker is retained for archival legacy plan compatibility. Fix invalid plans first, stale dependent proofs retest. Log completed/blocked phases.

Use Codex native tools. Follow explicit task scope, authorization and budget. Do not self-grant permission, install dependencies, publish or change workflow without human approval. Return concrete evidence; report uncertainty and unavailable capabilities.
