---
name: job-reporter
description: >
  Validates finished deterministic compute jobs, verifies output integrity at
  the POSIX storage path, and records structured lineage in manifest.json.
  Trigger on requests like "validate job_01", "close job", "generate job
  manifest", or "embeddings job finished". Updates JOB.md, jobs/INDEX.md, and
  .logbook.md. Do NOT use for hypothesis-testing experiments (use
  experiment-reporter) or planning (use job-planner).
metadata:
  category: research
---

# Job Reporter (Artifact Validation & Lineage)

## Purpose & Scope
- Closes **Jobs**: verifies that a produced object exists, passes its `JOB.md` integrity checks, and has complete reproducibility lineage in `manifest.json`.
- Operates inside `goals/<active_goal>/jobs/job_NN/`. If `Name`, `Runtime`, or `Active Goal` are not already in context, read `AGENTS.md` at repo root.
- **Evidence-grounded rule:** Never fabricate shapes, byte counts, hashes, or check results. Only report values directly observed from disk or verification commands. Never touch `utils/labs/`.
- For hypothesis-driven runs, use `experiment-reporter`.

## Core Workflow

### Step 1. Locate Job & Inspect Artifact
1. Locate `goals/<active_goal>/jobs/job_NN/` (ask only if ambiguous).
2. Read `JOB.md` to extract the target artifact, POSIX `--out` storage path, inputs, CLI command, and integrity checklist.
3. Inspect the actual artifact directory/files at the relative POSIX storage path (`goals/<active_goal>/data/<dir>` or `data/<asset>/payload`).

### Step 2. Run Integrity & Provenance Checks
Run lightweight foreground verification (<~60s) covering every check in `JOB.md`:
- File/directory existence and total `size_bytes` (`> 0`).
- Expected dimensions, tensor/array shape, row count, column schema, and dtype.
- Zero NaNs / nulls / corrupted records where applicable.
- Capture `git rev-parse HEAD` and `git status --short` (if dirty, warn in `manifest.json` and in your response that the commit does not capture uncommitted edits).

### Step 3. Write `manifest.json`
Write `goals/<active_goal>/jobs/job_NN/manifest.json` using this schema:

```json
{
  "job_id": "job_01",
  "goal": "<active_goal>",
  "name": "<Name from AGENTS.md>",
  "date": "YYYY-MM-DD",
  "status": "ready",
  "artifact": "<short description and format>",
  "storage_path": "goals/<active_goal>/data/<artifact_dir>",
  "size_bytes": 0,
  "git_commit": "<40-char SHA>",
  "git_dirty": false,
  "runtime": "<Runtime from AGENTS.md>",
  "inputs": ["<relative input paths or asset refs>"],
  "schema_or_shape": "<observed shape / columns / dtype>",
  "checks": {
    "non_empty": true,
    "shape_match": true,
    "zero_nans": true
  },
  "reproduce_cmd": "python -u scripts/<run_script>.py --out <target_dir> [flags]"
}
```

Set `status` strictly from observed evidence:
- `ready`: artifact exists and ALL integrity checks passed.
- `partial`: artifact exists but some records/checks failed or are incomplete.
- `failed`: missing artifact, empty output, or fatal runtime error.

### Step 4. Bookkeeping Close-Out (Same Turn)
1. **Update `JOB.md`:** Edit ONLY the `Status:` field in the header (`ready | partial | failed`).
2. **Update `goals/<active_goal>/jobs/INDEX.md`:** Set the job's row `Status` (`ready | partial | failed`) and confirm its `Storage` path.
3. **Append to `goals/<active_goal>/.logbook.md`:** Write a compact 3–4 line pointer entry (never dump raw arrays):
```markdown
## [YYYY-MM-DD HH:MM] - [job_NN — ready|partial|failed] ([Name])
- **Artifact:** `jobs/job_NN/manifest.json` → `<storage_path>`
- **Outcome:** <1-line summary: observed shape/rows, size, checks passed/failed>
- **Failure Postmortem:** <Only if failed: observed error, hypothesis, fix for next attempt>
- **Next:** <Downstream experiment, next job, or -promote data>
```

### Step 5. Report & Promotion Hint
Show a concise verification summary in your response (status, observed shape/size, check results, any dirty-repo warning). If `status == "ready"` and the object is reusable across goals/researchers, note:
> Ready to share with the team via `-promote data <src_in_goal_data> <asset_name> job_NN`.
