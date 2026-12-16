---
name: experiment-planner
description: >
  Designs rigorous, falsifiable computational and scientific experiments inside
  goals/<active_goal>/experiments/ (baseline comparisons, ablations, sweeps,
  benchmarks). Trigger on "experiment plan", "design an experiment", "ablation",
  "benchmark", or "evaluate hypothesis". Produces DESIGN.md with a mandatory
  Artifact Distribution Map (and an inline Implementation Map once approved). Do
  NOT use for deterministic artifact jobs like embedding extraction or
  preprocessing (use job-planner).
metadata:
  category: research
---

# Experiment Planner (Hypothesis-Driven Design)

## Scope & Strict Separation
- **Hypotheses only:** Every experiment tests a falsifiable claim. For deterministic object/dataset/embedding production, redirect to `job-planner`.
- **Primary path:** `goals/<active_goal>/experiments/exp_NN/` (strictly zero-padded: `exp_01`, `exp_02`, ...), reading `Name` and `Active Goal` from `AGENTS.md` at repo root if not already in context.
- **Code & data resolution:** Shared/goal code lives in `../../utils/pkg/` or `./utils/pkg/`; data lives in `../../data/` or `./data/`. **Never touch `utils/labs/`.**
- **Standalone fallback:** If no `goals/` directory exists in the workspace, confirm with the user and use `<Project>/experiments/exp_NN/` additively without moving existing files.
- **Pre-execution gate (NO separate implementation doc):** Phase 1 writes `DESIGN.md` — including a mandatory `## Artifact Distribution Map` across EVERY tier (Lean, Standard, and Full) — and waits for approval. Once approved and implementation is agreed, append `## Implementation Map` directly inside `DESIGN.md` before writing/running code.

## Core Workflow

### Step 0. Locate & Scaffold
1. Read `goals/<active_goal>/experiments/INDEX.md` (create if missing) and propose the next zero-padded `exp_NN`.
2. Confirm the path with the user, then scaffold `exp_NN/{scripts,results,reports/figures}`.

### Step 1. Capture Question & Pick Tier
Extract from context (ask 2–3 focused questions only if vague): **Hypothesis**, **Task/Data & Upstream `job_NN`s**, **Intervention vs. Baselines**, **Constraints/Compute**, **Stakes**.

Match plan depth to stakes (when in doubt, pick the smaller tier). **`## Artifact Distribution Map` is mandatory in EVERY tier (Lean, Standard, and Full — never omit or drop it)** and must concretely map every generated artifact (`scripts/`, `results/<condition>/`, metrics, `version.txt`, gitignored `checkpoints/`, `reports/figures/`, `reports/summary.md`, plus any `utils/pkg/` or `data/` outputs):
- **Lean:** Quick sanity check or single-afternoon run → use the **Lean Template** (~25–30 lines).
- **Standard:** Ablation, method/optimizer comparison → use the **Full Template**, dropping unused analytical sections (keep `Artifact Distribution Map`).
- **Full:** Paper submission, large sweep, multi-seed benchmark → **Full Template** with all sections and statistical tests.

### Step 2. Scan for Pitfalls & Enforce Rigor
Before writing `DESIGN.md`, check and flag any detected risk inline with `⚠️`:
- **Data leakage** (val/test stats in preprocessing) or **unfair baselines** (under-tuned baseline vs. tuned method).
- **Metric mismatch** (optimizing X, judging by Y) or **missing ablations** (unattributable gains).
- **Statistical rigor:** ≥3 seeds (≥5 for paper claims); report `mean ± std` (or 95% CI); paired t-test / Wilcoxon for small deltas; never tune/select on test set.
- **Reproducibility & Git hygiene:** Light metrics (`metrics.json`/`.csv`) and `results/<condition>/version.txt` (40-char `git rev-parse HEAD`; warn `⚠️` if dirty) live under `results/<condition>/`; heavy checkpoints/tensors must stay gitignored.
- **Compute check:** `total_cost = conditions × seeds × hours × cost_per_hr` — flag excessive sweeps and suggest smaller proxy checks first.

### Step 3. `DESIGN.md` Templates

#### Lean Template (Sanity Checks — Expand Concrete Paths in Artifact Map)
````markdown
# Experiment Design: [Title]
**Experiment:** goals/<active_goal>/experiments/exp_NN/ | **Goal:** <active_goal> | **Name:** <Name> | **Date:** YYYY-MM-DD | **Status:** planned

## Hypothesis
One falsifiable sentence.

## Setup
- Dataset / upstream `job_NN`, model, single varied factor (baseline vs. proposed), seeds (3–5 bullets).

## Metric & Decision
Primary metric + exact threshold deciding yes/no. Record `results/<condition>/version.txt` per run.

## Artifact Distribution Map
```text
goals/<active_goal>/
├── utils/pkg/<helper>.py                 # (Git) only if shared helper added
├── data/<derived_cache>/                 # (gitignored) only if cache created
└── experiments/exp_NN/
    ├── DESIGN.md                         # (Git) this design
    ├── scripts/<run_script>.py           # (Git) runner + config
    ├── results/<condition>/              # per real condition (replace <condition>)
    │   ├── metrics.json                  # (Git) light summary metrics
    │   ├── version.txt                   # (Git) 40-char commit SHA
    │   └── checkpoints/                  # (gitignored) heavy weights/tensors
    └── reports/summary.md                # (Git) Lean report
```
````

#### Full Template (Standard drops non-applicable analytical sections; always keep `Artifact Distribution Map` and replace `<condition>` with real conditions)
````markdown
# Experiment Design: [Title]
**Experiment:** goals/<active_goal>/experiments/exp_NN/ | **Goal:** <active_goal> | **Name:** <Name> | **Date:** YYYY-MM-DD | **Status:** planned

## 1. Hypothesis
Single falsifiable sentence with quantitative threshold (e.g., "Focal loss improves macro-F1 ≥ +0.02").

## 2. Experimental Setup
- **Dataset & Upstream Jobs:** relative paths (`../../data/<asset>/payload`, `./data/...`, `job_NN`), split, preprocessing.
- **Model & Process:** architecture (`utils/pkg/`), optimizer, LR, batch size, epochs/steps, seeds.
- **Hardware & Budget:** GPU/CPU, est. hours/run × runs = total budget.

## 3. Artifact Distribution Map
```text
goals/<active_goal>/
├── utils/pkg/<module>.py                 # (Git) if new shared module added
├── data/<derived_cache>/                 # (gitignored) if intermediate cache created
└── experiments/exp_NN/
    ├── DESIGN.md                         # (Git) design + Implementation Map
    ├── scripts/<configs_and_runners>     # (Git) run scripts & YAML configs
    ├── results/<condition>/              # per planned condition (baseline, proposed, ablations)
    │   ├── metrics.json                  # (Git) seed & aggregate metrics
    │   ├── version.txt                   # (Git) 40-char git SHA
    │   └── checkpoints/                  # (gitignored) heavy weights/tensors
    └── reports/
        ├── figures/<planned_plots>.png   # (Git) evaluation figures
        └── summary.md                    # (Git) final report
```

## 4. Conditions, Baselines & Ablations
| Condition | Role (Baseline / Proposed / Ablation) | Varied Factor | Expected Range |
|-----------|----------------------------------------|---------------|----------------|
| `baseline` | Baseline | ... | ... |

## 5. Evaluation & Decision Rules
- **Primary metric & threshold:** `<metric>` (success if `Δ ≥ ...`), **Secondary metrics:** `...`
- **Statistics:** N seeds (`mean ± std`), test (`paired t-test` / `Wilcoxon`), results written to `results/<condition>/metrics.*` + `version.txt`.
- **Decision rules:** If supported → `<next>`; if refuted → `<fallback>`; stopping criteria for sweeps.

## 6. Risks & Reproducibility
- `⚠️` Specific risks + mitigations (leakage, baseline fairness, metric mismatch).
- Checkpoints gitignored; frozen env; `version.txt` (40-char git SHA) logged per condition.
````

### Step 4. Index, Gate & Phase-2 `Implementation Map`
1. Write `DESIGN.md` using your native file-writing capability (not shell heredocs) and append a row to `goals/<active_goal>/experiments/INDEX.md` (create if missing):
```markdown
# Experiments Index — <active_goal>

| Exp | Name | Title | Status | Verdict | Date |
|-----|------|-------|--------|---------|------|
| [exp_01](exp_01/DESIGN.md) | <Name> | Focal vs. CE | planned | — | YYYY-MM-DD |
```
2. Show a brief summary (hypothesis + conditions + artifact distribution map + next step) and **wait for explicit user approval** before editing code.
3. **Phase 2 (After Design Approval):** Once scripts/configs are agreed upon, append this compact table directly to the bottom of `DESIGN.md` before launching runs (replaces separate implementation docs):
```markdown
## Implementation Map
| Condition | Script / Config | Upstream Jobs | Results Dir |
|-----------|-----------------|---------------|-------------|
| `baseline` | `scripts/run.py --cfg scripts/base.yaml` | `job_01` | `results/baseline/` |
```
4. On launch (`tmux` `<active_goal>_<exp_NN>`, active `Runtime`, `; bash`, fire-and-forget), flip `Status` to `running` in `DESIGN.md` and `experiments/INDEX.md`. Close by following the `experiment-reporter` skill (`reports/summary.md`) when results arrive.
