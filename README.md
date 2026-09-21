# Research Skills Collection

Repository of portable, general-purpose skills for AI agent harnesses, focused on scientific and computational research workflows. These skills are **harness-agnostic**: although developed and tested under Hermes Agent, they follow the standard `SKILL.md` convention (YAML frontmatter with `name`, `description`, `category`) and can be loaded by any agent framework or assistant runtime capable of reading markdown skill files — no Hermes-specific dependencies are required.

The collection currently provides three skills covering the full experimental research cycle: experiment design, results reporting, and rigorously governed co-research sessions.

## Skills

### [experiment-planner](experiment-planner/)
Generates structured, rigorous experiment plans for computational, data-driven, and scientific research — including baseline comparisons, ablation studies, hyperparameter sweeps, architecture searches, fine-tuning runs, and evaluation protocols. Produces a research-**design** plan (falsifiable hypothesis, conditions, metrics, decision rules); implementation planning is an explicit separate follow-up step.
- **Trigger phrases:** "experiment plan", "research plan", "design an experiment", "ablation study", "benchmark this", "evaluate my model".

### [experiment-reporter](experiment-reporter/)
Writes a structured report on experiment results, grounded strictly in the experiment's `DESIGN.md` and the actual results files. Intended for post-execution documentation: what was done, what was found, and what it means. Output is written to `experiments/exp_N/reports/summary.md`. Complements `experiment-planner`; not to be used for planning new experiments.
- **Trigger phrases:** "write a report", "summarise my results", "document what happened", "what did my experiment show".

### [research-init](research-init/)
Advanced co-research system with modular goal isolation, dynamic role management, runtime environment validation, and strict gatekeeping. Enforces an uncompromising session handshake (Role, Conda environment, Git branch, Active Goal) that acts as an explicit context-degradation canary. Uses path-agnostic, minimalist code executed in persistent detached tmux sessions, isolates research branches in autonomous goal directories, and enforces strict persistence triggers (`.discussion.md` on consensus, `.logbook.md` on experiment completion in `experiments/index.md`).
- **Trigger contexts:** research sessions requiring strict approval control and multi-goal project work.

## Installation

Copy the skill directory into the skills directory of your harness. For Hermes Agent:

```bash
cp -r <skill>/ ~/.hermes/skills/<skill>/
```

The skill is discovered automatically on the next session; verify with a skills listing (`skills_list`) or load with `skill_view(name='<skill>')`.

## Conventions

- Each skill lives in its own directory containing a `SKILL.md` with YAML frontmatter (`name`, `description`, `category`).
- Common category: `research`.
- Skills are self-contained: they rely only on standard agent tools (file read/write, shell execution, session management) as documented within each skill.

---

## Author

**Juan Sebastian Malagón Torres**
Computational genomics, bioinformatics and deep learning researcher.
