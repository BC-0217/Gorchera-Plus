Gorchera Plus 0.1.0 | English guide

Use Python 3.11+ from the repository root. This example calls no models. Review the plan, then replace PLAN_ID with the printed id.

python -m gplus plan examples/plan.json
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

1. Preflight: plan checks input paths and sizes plus Git state, commands and executables for engine jobs. doctor probes a separately installed engine.

2. Rules: put reviewed instructions in rules. Pin rules_file with rules_sha256 to stop on changes. Documents are not interpreted automatically.

3. Modes: inspect fingerprints files and verify compares expected hashes. implement, fix and integrate delegate to Gorchera.

4. Routing: select the first eligible enabled Codex or Claude profile. Quota is not queried live.

5. Scheduling: all needs must succeed first. slots limits concurrent engine jobs to 1–8.

6. Failures: audit groups errors from a JSON array of jobs. If stuck in submitting, reconcile with engine records before retrying.

7. Usage: cap input bytes and prompt length. Unreported tokens are unknown, not zero.

8. Handoff: handoff extracts status counts and a digest from a run. It drafts a RepoPlane checkpoint without sending it.

9. Review: review checks supplied evidence, challenges, answers and model names. Unresolved issues block dependents. No reviewers are invoked.

10. Monitoring: dashboard reads local state every second using Tk. mcp exposes preflight, runs and checkpoint drafts only, not execution.

Real engine jobs may cost money. Declared writes are not a sandbox. Use trusted repositories only. We tested engine connectivity and simulated jobs, not paid model runs.

https://github.com/BC-0217/Gorchera-Plus
