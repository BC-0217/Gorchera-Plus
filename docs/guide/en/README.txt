Gorchera Plus 0.6.0 | English guide
Only GorcheraPlus.exe is required. GorcheraProviders.exe is an optional dashboard.
MCP: 23 (default) / 25 (--worker) / 27 (manual) · CLI: 1 Codex / 2 Claude Code / 3 Gemini / 4 agy

Windows x64: keep the EXE in a permanent folder. Run it and select 1 for Codex, 2 for Claude Code or 3 for manual JSON. Install the chosen CLI first, then restart the client after registration. The default plan is a demo. Python commands below are for source users only.
https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0

All 23 MCP tools work without upstream Gorchera. At the second prompt Enter selects local checks, 1 Codex and 2 Claude Code. AI workers require login and cost approval. No files are sent by default; --share passes the selected inspect inputs. Jobs can run in parallel or in sequential chains. Inspect artifacts and diffs at review. Approval carries proposals forward without changing originals. Reconcile interrupted work before resuming. The separate engine below applies only to legacy run --engine.

gorchera_start_job {"goal":"Review","request_id":"review-001"}
gorchera_status {"job_id":"ID","wait":true}
gorchera_artifacts {"job_id":"ID"}
gorchera_diff {"job_id":"ID"}

MCP: plus_preflight {} | plus_runs {} | plus_checkpoint_draft {}
+ plus_audit {"jobs":[{"status":"done"}]} | plus_review {"packet": …} (examples/review.json)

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

10. Monitoring: dashboard reads local state every second using Tk. MCP: plus_preflight · plus_runs · plus_checkpoint_draft · plus_audit · plus_review.

Real engine jobs may cost money. Declared writes are not a sandbox. Use trusted repositories only. We tested engine connectivity and simulated jobs, not paid model runs.

https://github.com/BC-0217/Gorchera-Plus
