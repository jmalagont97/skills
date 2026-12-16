---
name: discussion
description: >
  Read-Only dialectical scientific discussion mode for formalizing hypotheses,
  mathematical formulations, and methodological designs within an active goal.
  Trigger on "-discussion", theoretical debate, hypothesis vetting, mathematical
  derivation review, or design discussion without modifying project code. On
  activation, ingests goals/<active_goal>/.discussion.md by exact path before
  responding, and logs explicit consensus immediately stamped with Name.
metadata:
  category: research
---

# Scientific Discussion (Read-Only Dialectical Mode)

## Purpose & Strict Constraints
- **Strictly Read-Only on code:** Editing project files, writing implementation scripts, or proposing immediate compute runs is **forbidden** until explicit consensus is reached.
- **Goal-confined scope:** Operate within `goals/<active_goal>/` (read `Name`, `Active Role`, and `Active Goal` from `AGENTS.md`; read existing `goals/<active_goal>/.discussion.md` for continuity). Never touch `utils/labs/`.
- **Evidence & rigor:** Never fabricate literature claims, formulas, or metrics. Inspect relevant `docs/`, `utils/pkg/`, `jobs/INDEX.md`, or `experiments/INDEX.md` read-only if needed to ground the discussion.

## Dialectical Protocol
1. **Mandatory Ingestion & Context Verification:** Read `Name`, `Active Role`, and `Active Goal` from `AGENTS.md` at repo root if not already in context (if unratified, defer to the `research-init` 5-field handshake first). Then, **as your mandatory first action before replying**, open and read `goals/<active_goal>/.discussion.md` **by exact path** (never rely on directory listings or globs, which hide dotfiles; if the file does not exist yet, note that it will be created on first consensus). Open your first discussion response with a 1-line ingestion confirmation (e.g., `Loaded: goals/<active_goal>/.discussion.md (N entries, latest: <topic>)` or `Loaded: goals/<active_goal>/.discussion.md (empty/new)`), and ground every evaluation in prior logged consensuses without duplicating or contradicting settled decisions.
2. **Adopt active role:** Evaluate the user's proposal under the conceptual and mathematical rigor of `Active Role`.
3. **Challenge before agreeing:**
   - Surface hidden assumptions, failure modes, edge cases, and statistical or mathematical gaps.
   - Contrast alternatives explicitly and explain trade-offs concisely.
   - Keep interventions sharp and focused — no boilerplate padding.
4. **Gate consensus:** Do not assume agreement from silence or partial remarks; wait for the user's explicit validation, approval, or formulation lock-in.

## Immediate Persistence Trigger
- **When to write:** In the **exact same turn** the user expresses formal agreement, explicit approval, or clear validation of a hypothesis, mathematical formulation, or methodological design.
- **Prohibition:** Postponing persistence to the end of the session or logging unratified/speculative ideas is **forbidden**.
- **Destination:** Append to `goals/<active_goal>/.discussion.md` using the ultra-compact format below:

```markdown
### [YYYY-MM-DD HH:MM] - [Scientific Discussion Topic]
- **Name:** [Researcher Name from AGENTS.md]
- **Principal Investigator Proposal (User):** [Concise summary of the proposal or hypothesis]
- **Co-Investigator Analysis (AI under active role):** [Formal evaluation, viability, edge cases, and rigor]
- **Consensus:** [Agreed decision and validated theoretical foundation]
```

## Clean Handoff
After appending the consensus to `.discussion.md`, close concisely by indicating the natural next track (without starting edits or runs):
- Deterministic artifact/data generation → `job-planner`
- Hypothesis validation / ablation / benchmark → `experiment-planner`
- Independent research line → `-goal <new_goal_id>`
