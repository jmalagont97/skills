# Research Skills Collection

Repository of portable, general-purpose skills for AI agent harnesses, focused on multi-researcher scientific and computational workflows. These skills are **100% harness-agnostic**: they follow the Agent Skills Open Specification (`SKILL.md` with YAML frontmatter `name`, `description`, `metadata.category: research`) and work cleanly across any agent harness (Claude Code, Codex CLI, Gemini CLI, Antigravity, Hermes Agent, Cursor, OpenCode, Windsurf, Copilot, etc.) with zero harness lock-in.

The collection provides **7 cohesive skills** separating project governance, theoretical discussion, deterministic object-producing jobs, hypothesis-driven experiments, and scientific presentations.

## Skills

### [research-init](research-init/)
Multi-researcher governance system with modular goal isolation (`goals/<goal_id>/`), `goals/INDEX.md`, runtime-agnostic persistent `tmux` fire-and-forget execution (Conda, `uv`, `venv`, Docker, Singularity/Apptainer, native), heavy-artifact Git hygiene, and strict gatekeeping. Enforces a zero-tolerance 5-field session handshake (`Name`, `Active Role`, `Runtime`, `Git Branch`, `Active Goal`) inside `AGENTS.md` (with optional gitignored `CLAUDE.md`/`GEMINI.md` symlinks and `-handshake [title]` / `-session [title]` titling, defaulting to `handshake`), coordinates `utils/pkg/` (with `utils/labs/` isolated inside each goal), and manages promotion via `-promote` (relative symlinks for `pkg`/`doc` and inverse datalake-owned promotion for `data`).
- **Trigger contexts:** `-session [title]`, `-handshake [title]`, `-goal`, `-promote`, `-summarise`, or multi-researcher project sessions requiring strict governance.

### [discussion](discussion/)
Read-Only dialectical scientific discussion skill for vetting hypotheses, mathematical derivations, and methodological designs within an active goal. Mandatorily ingests `goals/<active_goal>/.discussion.md` by exact path on activation before responding, challenges assumptions before agreeing, and logs explicit consensuses immediately into `.discussion.md` stamped with the researcher's `Name`.
- **Trigger phrases:** `-discussion`, theoretical debate, hypothesis vetting, mathematical derivation review, design discussion without code changes.

### [job-planner](job-planner/)
Plans deterministic, object-producing compute jobs (embedding extraction, dataset preprocessing, feature engineering, vector index building, data curation) inside `goals/<active_goal>/jobs/job_NN/`. Produces `JOB.md` with an explicit `## Artifact Distribution Map`, enforces mandatory `--out <dir>` CLI parameterization over POSIX storage (local or SeaweedFS `weed mount`), defines integrity checks, and updates `jobs/INDEX.md`.
- **Trigger phrases:** "prepare extraction job", "preprocessing pipeline", "build index job", "plan embedding job".

### [job-reporter](job-reporter/)
Validates finished deterministic compute jobs at their POSIX storage path, runs/records integrity checks, writes structured reproducibility lineage to `goals/<active_goal>/jobs/job_NN/manifest.json`, and updates `JOB.md`, `jobs/INDEX.md`, and `.logbook.md`.
- **Trigger phrases:** "validate job_01", "close job", "generate job manifest", "embeddings job finished".

### [experiment-planner](experiment-planner/)
Designs rigorous, falsifiable computational and scientific experiments inside `goals/<active_goal>/experiments/exp_NN/` (baseline comparisons, ablations, sweeps, benchmarks). Produces `DESIGN.md` across `Lean`, `Standard`, and `Full` tiers with a mandatory `## Artifact Distribution Map` in every tier, appends a compact `## Implementation Map` inside `DESIGN.md` after design approval, and registers the run in `experiments/INDEX.md`.
- **Trigger phrases:** "experiment plan", "design an experiment", "ablation study", "benchmark this", "evaluate hypothesis".

### [experiment-reporter](experiment-reporter/)
Writes concise, delta-oriented, evidence-grounded reports to `goals/<active_goal>/experiments/exp_NN/reports/summary.md` (`Lean` and `Standard`/`Full` templates, compatible with downstream tools such as Marp). Reconciles `DESIGN.md` and `## Implementation Map` against `results/`, enforces strict statistical reporting rules, and updates `DESIGN.md`, `experiments/INDEX.md`, and `.logbook.md`.
- **Trigger phrases:** "write a report", "summarise exp_N", "document results", "what did my experiment show".

### [marp](marp/)
Builds airy, mathematically rigorous, visually driven Marp presentations grounded in project artifacts (`DESIGN.md`, `results/`, `reports/summary.md`, codebases, or standalone technical topics). Enforces 100% native inline SVG diagrams and data charts, intra-slide progressive builds with zero page-to-page transitions, portable exports (`html`, `pdf`, `pptx-solid`, `pptx-editable`) via `scripts/marp_deck.py`, and mandatory visual inspection. Requires `uv`, Node/`npx`, and Chromium/Chrome (plus optional LibreOffice and `pdftoppm`).
- **Trigger phrases:** "create slides", "presentation", "deck", "Marp export".

## Installation

Copy the desired skill directories into your harness's project-level (`.agents/skills/`) or user-level skills directory (e.g. `~/.hermes/skills/`, `~/.claude/skills/`, `~/.gemini/skills/`, `~/.codex/skills/`):

```bash
cp -r research-init discussion job-planner job-reporter experiment-planner experiment-reporter marp ~/.hermes/skills/
```

For project-shared installation across a team:

```bash
mkdir -p .agents/skills && cp -r research-init discussion job-planner job-reporter experiment-planner experiment-reporter marp .agents/skills/
```

## Conventions

- **Open-spec `SKILL.md`:** Each skill lives in `<skill>/SKILL.md` with YAML frontmatter (`name`, `description`, `metadata.category: research`).
- **Dual-track research:** Object production (`job-planner` → `job-reporter`) is strictly separated from hypothesis validation (`experiment-planner` → `experiment-reporter`), with Read-Only theoretical alignment via `discussion`.
- **100% POSIX & harness-neutral:** Pure relative paths (`utils/pkg/`, `data/`, `goals/<goal_id>/`), `AGENTS.md` canonical state, and plain-text dash-prefixed commands (`-session`, `-goal`, `-promote`, `-discussion`, `-summarise`) that never collide with harness `/slash` commands.

---

## Author

**Juan Sebastian Malagón Torres**
Computational genomics, bioinformatics and deep learning researcher.
