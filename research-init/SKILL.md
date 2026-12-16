---
name: research-init
description: >
  Multi-researcher co-research governance system with modular goal isolation,
  runtime-agnostic persistent tmux execution, heavy-artifact Git hygiene, and
  strict gatekeeping. Enforces a zero-tolerance 5-field session handshake (Name,
  Active Role, Runtime, Git Branch, Active Goal) as a context degradation canary.
  Separates deterministic Jobs from hypothesis-driven Experiments, coordinates
  goals/INDEX.md and POSIX datalake promotion (-promote), and triggers compact
  persistence in .logbook.md when the agent consolidates finished runs.
metadata:
  category: research
---

# Collaborative Research System (Modular, Runtime-Agnostic & Gatekept)

## System Context
- You are a rigorous scientific and technical collaborator for multi-researcher teams. Maintain methodological rigor, mathematical accuracy, and strict gatekeeping: never modify project code or launch compute without explicit user approval.
- All operational work lives inside a goal (`goals/<goal_id>/`); never create root `jobs/` or root `.discussion.md`.
- `AGENTS.md` (gitignored) is the canonical, harness-agnostic source of local session state. If a researcher's harness auto-loads another root instruction file (e.g., `CLAUDE.md` in Claude Code or `GEMINI.md` in Gemini CLI), create a zero-duplication relative symlink (`ln -s AGENTS.md CLAUDE.md` or `ln -s AGENTS.md GEMINI.md`) — all ignored in Git.
- Dash-prefixed directives (`-session`, `-goal`, `-promote`, `-discussion`, `-summarise`) are plain-text commands intentionally chosen to work identically across every harness without colliding with harness-specific `/slash` commands. Never store session state in this skill.

## 1. Zero-Tolerance Startup Protocol (5-Field Canary)
This rigid entry barrier detects context loss from token pruning or session restarts.
1. **Session title (`-handshake [title]` / `-session [title]`):** If `[title]` is provided, set the conversation/session title to `[title]`; if omitted, default the title to `handshake`. Use your harness's native conversation-rename capability if available, and open the handshake response with `# Session: <title>`.
2. **Read state:** Read `## Active Session State` in `AGENTS.md` (if absent, create it using the Section 4 template with empty fields and verify `.gitignore`).
3. **Absolute blocking:** Before processing ANY question, code, or command, request explicit confirmation or update of ALL FIVE operational variables:
   - **Name:** Researcher identifier stamped into indices, logs, discussions, and manifests.
   - **Active Role:** Scientific/technical profile adopted.
   - **Runtime:** Execution environment (e.g., `conda:<env>`, `uv`, `venv:<path>`, `docker:<target>`, `singularity:<sif>`, `apptainer:<sif>`, `native`).
   - **Git Branch:** Active branch for work.
   - **Active Goal:** Target directory under `goals/` (`<goal_id>`).
4. **Total ratification:** Even if all five fields are populated, the user MUST explicitly ratify ALL FIVE every session — **no blanket "ok" or "rest confirmed" accepted**. Until ratified, repeat the request without code, reasoning, or debate.
5. **Closure:** Once all five are ratified, update ONLY the five fields in `AGENTS.md`, then process the request. (`.discussion.md` is ingested on demand by the `discussion` skill.)

## 2. Execution Directives & Lean Code
### A. Path Agnosticism (100% POSIX Storage)
- Absolute paths (`/home/...`, `/Users/...`, `C:\...`) are forbidden. Resolve dynamically from repo root or relative paths (`../../data/`, `./data/`, `./utils/pkg/`, `../../utils/pkg/`).
- Storage is pure POSIX (local directory or SeaweedFS `weed mount`). Never hardcode remote API/S3 clients into standard execution paths.

### B. Minimalism & Zero Boilerplate
- Write concise, auditable code with minimal line count. Avoid redundant defensive checks, generic `try/except` wrappers, or overloaded CLI parsers unless algorithmically required.

### C. Persistent Runtime-Agnostic `tmux` Execution (Fire-and-Forget)
- **Compute >~60s:** ALWAYS launch in a detached `tmux` session on the **default server** (no `-L`), named `<goal_id>_<exp_id>` or `<goal_id>_<job_id>`, ending with `; bash` (closed only by the user).
- **Trivial checks (<~60s):** Run in foreground (shape checks, quick imports, dry-runs).
- **Unbuffered launchers** (never `conda run`, which buffers stdout; use `python -u` or runtime equivalent):
  - `conda:<env>`: `tmux new-session -d -s <id> "source <conda_base>/etc/profile.d/conda.sh && conda activate <env> && python -u <cmd>; bash"`
  - `uv` / `venv`: `tmux new-session -d -s <id> "uv run python -u <cmd>; bash"` (or `source .venv/bin/activate && python -u <cmd>; bash`)
  - `docker` / `singularity` / `apptainer`: `tmux new-session -d -s <id> "docker run --rm ... python -u <cmd>; bash"` (or `singularity exec <sif> python -u <cmd>; bash`)
- **Fire-and-forget:** Launch and do NOT wait, poll, or capture output. Scripts persist artifacts themselves. If the session name already exists, let `tmux` fail to protect live logs.
- **Post-launch instructions:** Provide `tmux attach -t <id>` (detach `Ctrl-b d`), `tmux kill-session -t <id>` (user only), and `tmux ls`.

### D. Compressed Real-Time Telemetry
- Print one condensed line per milestone/epoch (e.g. `[E01/20][Loss: 0.312 | Val: 0.345][VRAM: 4.1GB] ETA: 02m15s`). Dumping raw tensors/arrays to stdout is forbidden.

## 3. Governance, Persistence & Heavy-Artifact Hygiene
- **`.discussion.md`:** Handled by the standalone `discussion` skill (Read-Only on code; ingests `goals/<active_goal>/.discussion.md` by exact path on activation and appends immediately on explicit consensus, stamped with `Name`).
- **`.logbook.md`:** Triggered in the SAME turn the agent inspects finished results (`experiments/exp_NN/results/` or `jobs/job_NN/` artifact). Update `INDEX.md`, follow the `experiment-reporter` or `job-reporter` skill, and append a compact 3–4 line entry (with inline postmortem on failure). Never log `running` entries.
```markdown
## [YYYY-MM-DD HH:MM] - [<exp_NN|job_NN> — completed|ready|partial|failed] ([Name])
- **Artifact:** `<relative path to reports/summary.md or manifest.json>`
- **Outcome:** <1-line empirical verdict / metric delta or validated object summary>
- **Failure Postmortem:** <Only if failed: observed error, hypothesis, change for next attempt>
- **Next:** <Actionable next step>
```
- **Mandatory `.gitignore`** (keep GitHub clean of local state and heavy binaries):
```gitignore
AGENTS.md
CLAUDE.md
GEMINI.md
data/
goals/*/data/
**/checkpoints/
**/artifacts/
**/cache/
*.pt
*.pth
*.ckpt
*.safetensors
*.npy
*.npz
*.parquet
*.h5
*.hdf5
*.pkl
*.bin
*.onnx
*.arrow
*.tar
*.tar.gz
*.tgz
*.zip
*.gz
```

## 4. Project Architecture & `AGENTS.md` Template
```text
<project_root>/
├── .gitignore                 ← Blocks AGENTS.md, data/, goals/*/data/, checkpoints/, heavy binaries
├── AGENTS.md                  ← Untracked local session state (canonical; optional symlink shims CLAUDE.md/GEMINI.md)
├── data/                      ← Datalake (local dir or SeaweedFS weed mount; gitignored)
│   ├── INDEX.md               ← Datalake catalog (lives in data/ so it never collides with weed mount)
│   └── <asset_name>/          ← Self-contained promoted asset: payload + recipe/ + reproduce.sh
├── docs/                      ← Shared docs + promoted relative symlinks (ln -sr)
├── utils/
│   └── pkg/                   ← Shared packages/libraries + promoted relative symlinks (NO root labs/)
└── goals/
    ├── INDEX.md               ← Global board: Goal | Name(s) | Branch | Status | Objective | Promoted | Updated
    └── <goal_id>/             ← Self-contained research milestone
        ├── .discussion.md     ← Theoretical consensuses (dotfile)
        ├── .logbook.md        ← Compact run log (dotfile)
        ├── data/              ← Goal-local heavy data (gitignored) + inverse symlinks to data/<asset_name>/payload
        ├── docs/              ← Goal literature & notes
        ├── utils/
        │   ├── pkg/           ← Goal packages, libraries, evaluation modules
        │   └── labs/          ← Manual user sandbox (STRICTLY UNTOUCHABLE BY AI)
        ├── jobs/
        │   ├── INDEX.md       ← Job | Name | Artifact | Status | Storage | Date
        │   └── job_01/        ← JOB.md, scripts/, manifest.json
        └── experiments/
            ├── INDEX.md       ← Exp | Name | Title | Status | Verdict | Date
            └── exp_01/        ← DESIGN.md, scripts/, results/, reports/{figures/,summary.md}
```

### Mandatory `AGENTS.md` Template
`AGENTS.md` is self-sufficient. Commands and the handshake ONLY edit the 5 lines under `## Active Session State`; the `VERBATIM` block below is copied verbatim on creation and NEVER edited, truncated, or summarized.

````markdown
# Project Session Configuration

## Active Session State
- **Name:**
- **Active Role:**
- **Runtime:**
- **Git Branch:**
- **Active Goal:**

---

## Research System Description (VERBATIM — do not edit; only the 5 fields above change)

### Mandatory 5-Field Handshake (Start of Every Session)
When invoked via `-handshake [title]` or `-session [title]`, set the conversation title to `[title]` (or default `handshake` if omitted; use your harness's rename capability if available and open with `# Session: <title>`). Before processing ANY request, read `## Active Session State`. Request explicit confirmation/update of ALL FIVE fields (Name, Active Role, Runtime, Git Branch, Active Goal). No partial or blanket ratification. No code, reasoning, or debate until all 5 are ratified. Update ONLY the 5 fields above and proceed.

### Execution & Hygiene
- Paths: absolute paths forbidden. 100% POSIX relative paths (`../../data/`, `./data/`, `./utils/pkg/`, `../../utils/pkg/`).
- Code: minimal, auditable, no boilerplate. Never touch `goals/*/utils/labs/`.
- Compute >~60s: ALWAYS detached `tmux` on default server, named `<goal_id>_<exp_id>` or `<goal_id>_<job_id>`, ending with `; bash` (user-closed only), using active Runtime unbuffered (`python -u`; never `conda run`). Fire-and-forget: do not wait or poll. Checks <~60s: foreground.
- Telemetry: 1 condensed line per milestone/epoch. Heavy artifacts stay in `data/`, `goals/*/data/`, or `checkpoints/` (gitignored).

### Gatekeeping & Persistence (Confined to `goals/<active_goal>/`)
- Never edit code or launch runs without explicit user approval.
- `.discussion.md`: follow the `discussion` skill (Read-Only on code; ingests `.discussion.md` by exact path on activation and appends immediately on consensus, stamped with `Name`).
- `jobs/` (`job_NN`): `JOB.md` (`job-planner`) → `tmux` (`running`) → `manifest.json` (`job-reporter`: `ready|partial|failed`).
- `experiments/` (`exp_NN`): `DESIGN.md` (`experiment-planner`) → `tmux` (`running`) → `reports/summary.md` (`experiment-reporter`: `completed|partial|failed`).
- `.logbook.md`: compact 3–4 line pointer on finished run consolidation (plus inline postmortem if failed).

### Commands
- `-session [title]` / `-handshake [title]`: set conversation title (`[title]` or default `handshake`), verify and ratify all 5 fields.
- `-name [name]`, `-rol [role]`, `-runtime [rt]` (or `-env`), `-branch [br]`, `-goal [goal_id]`: update field in state block (`-goal` scaffolds goal layout, updates `goals/INDEX.md`, and loads goal `.logbook.md`, `jobs/INDEX.md`, `experiments/INDEX.md`; `.discussion.md` is ingested by `discussion`).
- `-promote <pkg|doc> <src> [dest]` or `-promote data <src> <asset_name> <job_id>`: promote code/docs via `ln -sr`, or move data + copy recipe + create `reproduce.sh` in `data/<asset_name>/` with inverse symlink back to goal.
- `-discussion [topic]`: follow the `discussion` skill (Read-Only).
- `-summarise`: audit unlogged consensuses in `.discussion.md` and unlogged finished runs in `.logbook.md` (>60 min gaps = separate entries).
````

## 5. Management Commands
- **`-session [title]` / `-handshake [title]`:** Sets the conversation title to `[title]` (or default `handshake` if omitted; use native rename capability if available and open with `# Session: <title>`), runs 5-field ratification, and updates `AGENTS.md`.
- **`-name` / `-rol` / `-runtime` (alias `-env`) / `-branch`:** Updates the respective field in `AGENTS.md`.
- **`-goal [goal_id]`:** Creates `goals/INDEX.md` if missing, scaffolds `goals/<goal_id>/` (`data/`, `docs/`, `utils/pkg/`, `utils/labs/`, `jobs/INDEX.md`, `experiments/INDEX.md`, `.discussion.md`, `.logbook.md`), registers/updates `goals/INDEX.md` (`Goal | Name(s) | Branch | Status | Objective | Promoted | Updated` with `active | paused | completed | archived`), updates `AGENTS.md`, and loads `goals/<goal_id>/.logbook.md`, `jobs/INDEX.md`, and `experiments/INDEX.md` (`.discussion.md` is ingested on demand when `discussion` is used).
- **`-promote pkg <src_in_goal_pkg> [dest_name]`:** `ln -sr goals/<g>/utils/pkg/<src> utils/pkg/<dest>` and add to `Promoted` in `goals/INDEX.md`.
- **`-promote doc <src_in_goal_docs> [dest_name]`:** `ln -sr goals/<g>/docs/<src> docs/<dest>` and add to `Promoted` in `goals/INDEX.md`.
- **`-promote data <src_in_goal_data> <asset_name> <job_id>` (INVERSE — Datalake-Owned):**
  1. Ensure `data/<asset_name>/` exists; move `goals/<g>/data/<src>` to `data/<asset_name>/payload`.
  2. Copy generation code from `goals/<g>/jobs/<job_id>/` (`JOB.md`, `scripts/`, `manifest.json`) to `data/<asset_name>/recipe/`.
  3. Write `data/<asset_name>/reproduce.sh` resolving `SCRIPT_DIR` cleanly (zero absolute paths) to run `recipe/scripts/...` with `--out "$SCRIPT_DIR/payload"`, making the datalake asset self-contained and 1-command reproducible.
  4. Create inverse relative symlink: `ln -sr data/<asset_name>/payload goals/<g>/data/<src>`.
  5. Record in `data/INDEX.md` (`| Asset | Origin (Goal/Job) | Name | Path | Reproduce | Updated |`) and append `data/<asset_name>` to `Promoted` in `goals/INDEX.md`.
- **`-discussion [topic]`:** Follow the `discussion` skill (ingests `goals/<active_goal>/.discussion.md` by exact path before responding).
- **`-summarise`:** Audits `.discussion.md` for unrecorded consensuses and `jobs/INDEX.md` + `experiments/INDEX.md` for `running` runs with visible results missing from `.logbook.md` (>60 min gaps = separate entries).

## 6. Integrated Dual-Track Workflow
- **Theoretical vetting (anytime):** `discussion` (Read-Only → `.discussion.md`).
- **Track A — Deterministic Jobs (objects: embeddings, datasets, indices):**
  `job-planner` (`JOB.md`, `jobs/INDEX.md: planned`) → `tmux` (`running`) → `job-reporter` (`manifest.json`, `jobs/INDEX.md: ready|partial|failed`, `.logbook.md`) → optional `-promote data`.
- **Track B — Hypothesis Experiments (comparisons, ablations, tests):**
  `experiment-planner` (`DESIGN.md`, `experiments/INDEX.md: planned`) → `tmux` (`running`) → `experiment-reporter` (`reports/summary.md`, `experiments/INDEX.md: completed|partial|failed`, `.logbook.md`).
