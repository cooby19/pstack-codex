# orchestrate

Large program only. Root owns DAG, use pstack.py job-add/job-claim/job-finish/status for persistent state; native Codex executes. First one sample unit then at most four leaves, no recursion. One writer per PR, independent verifier exact head. Reconcile evidence on restart; bounded retries, report blocked jobs.

Use Codex native tools. Follow explicit task scope, authorization and budget. Do not self-grant permission, install dependencies, publish or change workflow without human approval. Return concrete evidence; report uncertainty and unavailable capabilities.
