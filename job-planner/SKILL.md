---
name: job-planner
description: >
  Plans deterministic, object-producing compute jobs (embedding extraction,
  dataset preprocessing, feature engineering, vector index building, data
  curation) inside goals/<active_goal>/jobs/. Produces JOB.md with an
  explicit Artifact Distribution Map. Trigger on requests to prepare or design
  a data/artifact generation pipeline, extraction job, or preprocessing job. Do
  NOT use for hypothesis-testing experiments (use experiment-planner) or
  post-run validation (use job-reporter).
metadata:
  category: research
---

# Job Planner (Deterministic Object Production)

## Purpose & Scope
- Designs **Jobs**: deterministic pipelines whose output is a concrete **artifact/object** (embeddings, preprocessed splits, indices, caches), NOT a hypothesis test.
- Operates inside `goals/<active_goal>/jobs/job_NN/` (strictly zero-padded: `job_01`, `job_02`, ...). If `Name`, `Runtime`, or `Active Goal` are not already in context, read `AGENTS.md` at repo root.
- Shared/goal code lives in `../../utils/pkg/` or `./utils/pkg/`; data lives in `../../data/` or `./data/`. **Never touch `utils/labs/`.**
- If the request actually tests a falsifiable claim or compares models/methods to decide a hypothesis, redirect to `experiment-planner`.

## Core Workflow

### Step 0. Locate & Scaffold
1. Read `goals/<active_goal>/jobs/INDEX.md` (create if missing with header below) and identify the next zero-padded `job_NN`.
2. Confirm the target path `goals/<active_goal>/jobs/job_NN/` with the user, then scaffold `scripts/` inside it.

### Step 1. Capture the Job Contract
Extract from the conversation (ask 1–2 focused questions only if critical details are missing):
- **Target artifact:** Exact output object, format (e.g., `.parquet`, `.npy`, `.safetensors`, FAISS index), and expected schema/shape.
- **Inputs:** Upstream `data/` paths, promoted `data/<asset>/payload` assets, or prior `job_NN` outputs (with versions/hashes if known).
- **Transformation & parameters:** Model/checkpoint/tokenizer, preprocessing rules, batch size, precision, seed (if stochastic).
- **POSIX storage target:** `goals/<active_goal>/data/<artifact_name>/` (or SeaweedFS `weed mount` path under `data/`). Verify `.gitignore` covers the output directory and binary extensions.
- **Integrity checks:** Concrete post-run assertions (file existence, non-zero bytes, exact shape/row count, 0 NaNs/nulls, dtype/columns).

### Step 2. Mandatory `--out` Parameterization Rule
- Every generation script MUST accept an explicit output destination CLI argument (`--out <dir>`), with **zero hardcoded absolute paths** (`/home/...`, `/Users/...`, `C:\...`).
- All other paths must resolve relative to repo root or via CLI args, ensuring the job is 100% reproducible and ready for `-promote data <src> <asset_name> <job_NN>`.

### Step 3. Write `JOB.md` & Update `jobs/INDEX.md`
Write `goals/<active_goal>/jobs/job_NN/JOB.md` using your native file-writing capability (not shell heredocs) with the compact template below (~25–35 lines). Replace all placeholders in `## Artifact Distribution Map` with concrete filenames and directories:

````markdown
# Job Specification: [Short Descriptive Title]
**Job:** goals/<active_goal>/jobs/job_NN/ | **Goal:** <active_goal> | **Name:** <Name> | **Date:** YYYY-MM-DD | **Status:** planned

## Target Artifact
- **Object:** <what is produced and format>
- **Output (`--out`):** `goals/<active_goal>/data/<artifact_dir>/`

## Inputs
- `<relative path or data/<asset>/payload>` — <role / version>

## Script & Parameters
- **Script:** `scripts/<run_script>.py` (uses `../../utils/pkg/` / `./utils/pkg/`)
- **CLI contract:** `python -u scripts/<run_script>.py --out <target_dir> [flags]`
- **Key params:** <model/checkpoint, batch size, dtype, seed>

## Artifact Distribution Map
```text
goals/<active_goal>/
├── utils/pkg/<helper_module>.py          # (Git) if new shared helper added
├── jobs/job_NN/
│   ├── JOB.md                            # (Git) this spec
│   ├── scripts/<run_script>.py           # (Git) parameterized --out runner
│   └── manifest.json                     # (Git) generated on close by job-reporter
└── data/<artifact_dir>/                  # (gitignored / POSIX storage via --out)
    └── <expected_output_file(s)>         # produced artifact payload
```

## Storage & .gitignore Check
- POSIX storage verified under gitignored `data/` path (`goals/<active_goal>/data/` or datalake mount).

## Integrity Checks
- [ ] Artifact exists and is non-empty (`size_bytes > 0`)
- [ ] Expected shape / row count / schema: `<exact expectation>`
- [ ] Zero NaNs / corrupted records
````

Update `goals/<active_goal>/jobs/INDEX.md` (create if absent):

```markdown
# Jobs Index — <active_goal>

| Job | Name | Artifact | Status | Storage | Date |
|-----|------|----------|--------|---------|------|
| [job_01](job_01/JOB.md) | <Name> | <short artifact desc> | planned | `goals/<active_goal>/data/<dir>` | YYYY-MM-DD |
```

### Step 4. Gatekeeping Handoff
- Show a concise summary (target artifact, `--out` path, artifact distribution map, integrity checks) and **wait for explicit user approval** before writing scripts in `scripts/` or launching execution.
- Remind the user that execution >~60s runs in detached `tmux` (`<active_goal>_<job_NN>`, active `Runtime`, `; bash`, fire-and-forget), flipping `Status` to `running` in `JOB.md` and `jobs/INDEX.md` on launch, and closing via `job-reporter` once finished.
