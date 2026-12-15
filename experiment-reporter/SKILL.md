---
name: experiment-reporter
description: >
  Writes concise, evidence-grounded experiment reports to
  goals/<active_goal>/experiments/exp_NN/reports/summary.md (compatible with
  marp). Reconciles DESIGN.md (and its Implementation Map) against actual
  results/ outputs, updates DESIGN.md status, experiments/INDEX.md, and
  .logbook.md. Trigger on "write a report", "summarise exp_N", "document
  results", or when an experiment run finishes. Do NOT use for deterministic
  jobs (use job-reporter) or planning (use experiment-planner).
metadata:
  category: research
---

# Experiment Reporter (Delta-Oriented Evidence Report)

## Scope & Principles
- **Path & compatibility:** Writes to `goals/<active_goal>/experiments/exp_NN/reports/summary.md` (standard path compatible with downstream report/presentation tools such as Marp; or `<Project>/experiments/exp_NN/reports/summary.md` in standalone projects).
- **Delta-oriented (token-efficient):** `DESIGN.md` already holds the full setup and `## Implementation Map`. **Do NOT re-copy setup sections or checklists** — report what actually happened, the numbers, any deviations, and the verdict.
- **Evidence-grounded:** Cite only numbers observed in `results/<condition>/metrics.*`, `version.txt`, and existing `reports/figures/`. Never fabricate figures, p-values, or missing runs. Never touch `utils/labs/`.

## Core Workflow

### Step 0. Locate & Read Inputs
1. If `Name` or `Active Goal` are not already in context, read `AGENTS.md` at repo root. Locate `exp_NN/` (confirm path if not provided). Verify `DESIGN.md` (or legacy `PLAN.md` — backward-compatible silently) and/or `results/` exist. If neither exists, stop and ask the user for exact paths.
2. Read `DESIGN.md` (including `## Implementation Map`; if an older experiment has a separate `IMPLEMENTATION.md`, read it silently too). If no design doc exists, warn `⚠️ No DESIGN.md found; reporting results only`.
3. Inspect `results/<condition>/` (`metrics.*`, `version.txt`), `scripts/` configs if needed, and list `reports/figures/`.

### Step 1. Reconcile Design vs. Reality
Compare `DESIGN.md` conditions/baselines/ablations/seeds against `results/` subdirectories:
- **Coverage gap** (planned condition missing) → write `_Not run_` in tables and explain under Missing Data / Caveats.
- **Build deviation** (`Implementation Map` or configs differ from `DESIGN.md`) → flag explicitly under Deviations (and add `⚠️` to Summary if significant).
- **Missing `version.txt`** → flag `⚠️` in Versioning.

### Step 2. Write `reports/summary.md` (Match `DESIGN.md` Tier)

#### Lean Report (When `DESIGN.md` is Lean)
```markdown
# Experiment Report: [Title]
**Experiment:** goals/<active_goal>/experiments/exp_NN/ | **Goal:** <active_goal> | **Name:** <Name> | **Date:** YYYY-MM-DD | **Status:** completed|partial|failed

## Verdict
**Hypothesis:** _exact sentence from DESIGN.md_
**Verdict:** ✅ Supported / ❌ Refuted / ⚠️ Inconclusive — `<1-sentence metric delta vs. threshold>`.

## Results
| Condition | Primary Metric | N seeds | Δ vs. Baseline | Version (`version.txt`) |
|-----------|---------------|---------|----------------|-------------------------|
| `baseline` | 0.812 | 3 | — | `a3f9c21` |

## Deviations & Caveats
- <Actual deviations, missing runs, or "None.">

## Next Step
- <Concrete follow-up action>
```

#### Standard / Full Report (Delta-Oriented — No Redundant Setup Copy)
```markdown
# Experiment Report: [Title]
**Experiment:** goals/<active_goal>/experiments/exp_NN/ | **Goal:** <active_goal> | **Name:** <Name> | **Plan Date:** YYYY-MM-DD | **Report Date:** YYYY-MM-DD | **Status:** completed|partial|failed

## 1. Summary & Verdict
**Hypothesis:** _exact sentence from DESIGN.md_
**Verdict:** ✅ Supported / ❌ Refuted / ⚠️ Inconclusive
2–3 sentences stating the primary metric delta, threshold outcome, and key takeaway (flag `⚠️` if major deviations occurred).

## 2. Results
### Primary Metric (Threshold: `<from DESIGN.md>`)
| Condition | Mean ± Std | N seeds | Δ vs. Best Baseline | Status |
|-----------|------------|---------|---------------------|--------|
| `baseline` | 0.812 ± 0.008 | 5 | — | ✅ |
| `proposed` | 0.834 ± 0.006 | 5 | **+0.022** | ✅ |

- **Secondary Metrics:** <concise table or bullets vs. DESIGN.md expectations>
- **Ablations (if applicable):** <compact table isolating each component; `_Not run_` if missing>
- **Figures:** <relative links to existing `reports/figures/*.png` + 1-line observation; never invent figures>

## 3. Statistical Analysis
- **Test & Result:** `<paired t-test / Wilcoxon / none>` | `p = <val>` | `95% CI: [low, high]` | `<significant / not significant>`.
- **Rule:** Compute ONLY if per-seed values exist (`N ≥ 3`). If only pre-computed aggregates exist, state `"Per-seed values unavailable; significance test not computed"` and do NOT invent p-values.

## 4. Deviations from Design & Missing Data
- **Build/Config Deviations:** <differences vs. DESIGN.md & Implementation Map, or "None.">
- **Missing Runs / Caveats:** <every unrun condition/ablation/seed, or "All planned runs completed.">

## 5. Versioning & Reproducibility Check
| Condition | `version.txt` SHA / Tag | Seeds Logged | Configs Saved | Heavy Artifacts Gitignored |
|-----------|-------------------------|--------------|---------------|----------------------------|
| `baseline` | `a3f9c21...` | ✅ / ❌ | ✅ / ❌ | ✅ / ❌ |

## 6. Conclusions & Next Steps
- **Established / Uncertain:** <2–3 crisp bullets>
- **Follow-up:** <reference `exp_NN`/`job_NN` or suggest `experiment-planner` / `job-planner`>
```

### Step 3. Lifecycle Close-Out (Same Turn)
1. Write `goals/<active_goal>/experiments/exp_NN/reports/summary.md`.
2. **Update `DESIGN.md`** (or legacy `PLAN.md`): edit ONLY the `Status:` field (`completed | partial | failed`).
3. **Update `goals/<active_goal>/experiments/INDEX.md`:** set `Status` (`completed | partial | failed`) and `Verdict` (`✅ | ❌ | ⚠️`).
4. **Append to `goals/<active_goal>/.logbook.md`:** write a compact 3–4 line entry (plus inline postmortem if `failed`):
```markdown
## [YYYY-MM-DD HH:MM] - [exp_NN — completed|partial|failed] ([Name])
- **Artifact:** `experiments/exp_NN/reports/summary.md`
- **Outcome:** <Verdict icon + 1-line metric delta vs. threshold>
- **Failure Postmortem:** <Only if failed: observed error, hypothesis, change for next attempt>
- **Next:** <Follow-up step>
```
5. Present the Summary/Verdict and Next Steps concisely in your response.
