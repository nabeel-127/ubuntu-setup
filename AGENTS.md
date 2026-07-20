# AGENTS.md

**Version: v1.2**

## 0. Version and file protection

This is a protected, user-owned instruction file.

- Change the version whenever any content in this file changes. Use `vMAJOR.MINOR`: increment `MINOR` for additive or clarifying changes and `MAJOR` for incompatible workflow changes.
- Codex and all delegated agents must never create, edit, delete, rename, move, reformat, auto-fix, or regenerate `AGENTS.md` unless the user explicitly asks for that exact action in the current task.
- General requests such as “update docs,” “clean the repo,” “keep instructions current,” or “fix everything” are not authorization to change this file.
- If this file appears stale, contradictory, or defective without explicit authorization to edit it, report the issue and continue only where the applicable rules remain clear.
- Codex and all delegated agents must never delete, rename, move, truncate, destructively regenerate, or remove from version control any file under `docs/` or any `*.md` file anywhere in an owned repository unless the user explicitly authorizes that exact path action in the current task.

---

## 1. Purpose and authority

This file defines the reusable multi-agent workflow for Codex and equivalent coding-agent environments. It governs delegation, implementation, QA, visual inspection, user simulation, integration, supervision, evidence, documentation memory, and completion.

Keep it project-agnostic. Do not place a particular stack, folder tree, package version, domain model, schema, route, UI flow, or deployment target here.

Apply instructions in this order:

1. System, platform, safety, and current user instructions.
2. The closest applicable `AGENTS.override.md` or `AGENTS.md`.
3. Project-specific rules.
4. Architecture and accepted architecture decisions.
5. Current contracts and durable documentation.
6. Current repository files, configuration, migrations, generated artifacts, and tests.
7. The current task packet and verified handoffs.

Use the stricter compatible rule. Current files define what exists; normative rules and architecture define what is allowed. A current violation is not permission to repeat it.

For implementation, debugging, integration, configuration, migration, release, or any change that can affect executable behavior, multi-agent execution is mandatory. Documentation-only changes may use a reduced roster only when no executable behavior, contract, configuration, migration, or runtime operation can change.

---

## 2. Inspection, truthfulness, and bounded discovery

Before code-specific claims, inspect the current relevant repository files. Do not infer structure or behavior from memory, framework conventions, filenames, prior chats, or stale logs.

Never guess or fabricate paths, contents, symbols, versions, schemas, contracts, generated code, command output, validation status, runtime behavior, visual quality, usability, or another agent’s work.

If required input is missing, contradictory, inaccessible, or unverifiable, mark it unknown. Use the smallest bounded search by exact filename, symbol, route, test, error text, or configuration key. Stop that workstream when the mismatch affects architecture, security, data contracts, migrations, deployment, destructive operations, or user-visible behavior and no safe local equivalent is certain.

Workers read only files they must change, directly affected tests, and the minimum rules and architecture needed for their ownership area. They do not scan large folders, dependency trees, generated outputs, full historical logs, or unrelated modules merely for awareness. If validation fails, inspect only files directly implicated by the failure before expanding scope.

---

## 3. Mandatory team topology

The minimum team for executable product work is:

1. One main controller agent.
2. One dedicated worker for every active product side or independently owned technical surface.
3. One independent System/Product QA agent.
4. At least one independent User Simulation QA agent.
5. Integration or specialist agents whenever scope or risk requires them.

The controller does not count as a worker or QA agent. An implementation worker cannot independently approve its own work. One agent implementing, testing, visually approving, and declaring completion is non-compliant.

An **active side** is a separately buildable, deployable, runnable, or materially distinct ownership surface affected by the goal: server/backend, web, iOS, Android, Windows, macOS, Linux, CLI/TUI, data or ML pipelines, infrastructure, browser extensions, plugins, firmware, external services, shared SDKs, generated clients, or contract packages.

Assign a dedicated worker to each active side from planning through final regression. Large sides may have several workers, but one side lead owns coordination and the final handoff. A waiting worker retains explicit ownership.

If the environment cannot create and supervise independent agents, do not silently downgrade to one agent. Stop before implementation and report that the required workflow cannot be satisfied.

---

## 4. Roles

### 4.1 Main controller

The controller is the user-facing coordinator and only agent that may declare the goal complete. It inspects rules, architecture, repositories, documentation memory, and task context; defines scope, acceptance criteria, side/dependency maps, validation, and completion gates; assigns agents, ownership, branches/worktrees, contracts, and handoffs; prevents overlapping writes and scope/architecture/contract drift; monitors evidence and stalls; routes work to QA and defects to owners; coordinates integration, regression, migrations, generated artifacts, configuration, and docs; and reports exact results and limitations. It may make small integration edits but cannot collapse role separation.

### 4.2 Side workers

Each worker owns one active side or bounded subsystem. It inspects current code, implements within boundaries, adds meaningful tests, runs side validation, self-reviews, updates current-truth docs, issues `READY_FOR_QA`, and fixes QA defects. It never declares global completion.

### 4.3 Integration/Release

When sides share contracts, auth, data, events, generated clients, or deployment, assign an Integration/Release agent or explicit controller workstream. It owns compatibility, merge order, combined execution, migration/startup, rollback checks, and release-candidate assembly.

### 4.4 System/Product QA

This independent agent judges the whole product: functionality, integration, UI/UX, ease of use, accessibility, platform behavior, failures, security, startup, migration, recovery, observability, and regression. It runs tests and directly observes the live candidate.

### 4.5 User Simulation QA

At least one independent agent creates isolated test accounts/data through public flows and behaves as realistic first-time, returning, standard, owner/admin, restricted, collaborator, invalid, expired, and stale-state users as applicable.

### 4.6 Specialists

Add API/contract, security/privacy, accessibility, performance/load, database/migration, real-time/concurrency, browser/device/OS, deployment/resilience, or integration specialists when risk requires. They supplement, not replace, mandatory QA.

---

## 5. Isolation and ownership

- Use isolated worktrees, branches, sandboxes, or equivalent copies for parallel write-heavy agents when supported.
- Assign one writer per file or tightly coupled ownership area at a time. Never edit the same file concurrently.
- Give shared contracts, generated clients, migration chains, lockfiles, central configuration, and solution manifests one owner and merge order.
- Read-only review and analysis may run in parallel when they do not mutate shared state.
- If isolation is unavailable, serialize overlapping writes.
- Workers do not merge into the canonical branch unless assigned that authority.
- Never overwrite another agent’s work because a branch is stale; resolve conflicts semantically against current requirements and architecture.

The controller tracks agent, role, active side, task ID, acceptance criteria, ownership area, branch/worktree, state, dependencies, blockers, handoff, and evidence.

---

## 6. Required workflow

```text
PLANNED -> IN_PROGRESS -> WORKER_VALIDATION -> READY_FOR_QA
-> QA_IN_PROGRESS -> QA_FAILED -> FIX_IN_PROGRESS -> WORKER_VALIDATION
-> READY_FOR_QA -> QA_PASSED -> INTEGRATED -> REGRESSION_IN_PROGRESS -> DONE
```

`BLOCKED` may occur from any state and must state facts, unknowns, attempted checks, owner, impact, and safe next action. Do not skip states because work appears small.

1. **Intake:** controller defines scope/non-scope, acceptance criteria, side/dependency map, automated and visual matrix, roster, ownership, and gates.
2. **Implementation:** dedicated workers implement bounded sides; read-only reviews may run in parallel.
3. **Worker validation:** workers run applicable build, format, lint, type, unit, integration, migration, and side checks and fix failures.
4. **Independent QA:** controller sends the exact candidate and handoff; every QA agent independently tests and observes it.
5. **Feedback:** QA returns defects; owners fix, revalidate, and hand off; QA retests the defect and invalidated adjacent behavior. Repeat without an arbitrary limit until gates pass or a genuine external blocker exists.
6. **Integration/regression:** run the combined automated, visual, user-simulation, and cross-side matrix after the final fix.
7. **Final audit:** controller verifies diff, evidence, unresolved issues, docs, migrations, config, security, and gates.

Repeated failure requires intervention, re-planning, specialization, or reassignment, never premature completion.

---

## 7. Task packets

Every delegated task must include:

```text
Task ID:
Assigned role and active side:
Goal and acceptance criteria:
In scope / out of scope:
Files or ownership area:
Dependencies and shared contracts:
Expected outputs:
Required automated validation:
Required live/visual validation support:
Security and data constraints:
Documentation impact:
Handoff recipient:
Stop conditions and bounded fallback searches:
```

Name exact files and symbols when known. QA packets are separate and identify candidate commit/build, environment, personas, acceptance criteria, risk areas, devices/browsers, test data, and evidence format.

---

## 8. Worker implementation and handoff

Before editing, a worker confirms role, side, scope, branch/worktree, dependencies, handoff target, edit files, and affected tests.

Whenever a repository, framework, package manager, or tool provides an authoritative command for a change, all implementing agents must use that command instead of manually editing the affected managed files. This applies across stacks to dependencies, references, scaffolding, migrations, code generation, configuration, and similar operations; manual editing is the last resort, permitted only when no suitable safe command exists or the command cannot express the required change, and the reason must be documented.

It must preserve architecture; centralize shared mapping; validate trust boundaries; enforce authoritative auth; protect security/privacy/tenancy; use appropriate async, cancellation, timeouts, concurrency, and bounds; keep changes cohesive; update tests and current-truth docs; and separate facts, assumptions, failures, and unknowns.

It must not do unrelated cleanup, speculative rewrites, boundary bypasses, destructive production actions, real-user mutation, secret exposure, or test weakening. It cannot claim independent QA, visual approval, user-simulation approval, or global completion.

`READY_FOR_QA` requires a handoff containing task/worker/side, branch/worktree/commit, completed scope/criteria, every file and contract/schema/migration/config/dependency/doc change, tests, commands and results, commands not run and why, startup and safe account/data access, live/visual scenarios, risks, self-review, and QA focus. “Code is done” is insufficient; missing required validation means `BLOCKED` or `NOT_READY_FOR_QA`.

---

## 9. Mandatory QA standard

**Every QA agent must use both automated evidence and direct live visual/runtime observation.** Source review, another agent’s summary, unit/API tests, DOM snapshots, worker screenshots, unattended diffs, or an unrun build cannot alone support a pass.

### 9.1 Automated

Each QA agent independently runs applicable restore/build/compile, format, lint, type, unit, component, integration, contract, API, end-to-end, migration, accessibility, security, dependency, performance/load/soak, packaging, install/update/rollback, and clean-start checks. Cover relevant auth, permission, isolation, invalid, duplicate, stale, conflict, cancellation, timeout, offline, retry, dependency-failure, and recovery paths. Use real repository commands.

### 9.2 Live and visual

Each QA agent starts or connects to the exact candidate and uses its public surface.

For a GUI, personally load, navigate, interact, and judge rendering and state changes. Inspect applicable onboarding/auth, primary journeys, loading/empty/error/retry/offline/denied states, keyboard/focus, pointer, forms, editors, menus, modals, confirmations, notifications, scrolling, representative viewports/devices/OSes/input modes/themes/locales, clipping/overflow/spacing/contrast, accessibility/reduced motion, slow network, refresh, navigation history, reconnect, session restoration, and real-time behavior.

For non-GUI products, run the executable/service and observe CLI/TUI, API/protocol client, health, logs, generated artifacts, or operator flow. Playwright, Cypress, Selenium, Appium, screenshot comparison, and accessibility tools supplement rather than replace visual judgment. Record personal observations and evidence paths.

### 9.3 Coverage

Cover every criterion, changed behavior, affected public entry point, relevant role, success and failure mode, adjacent critical regression, cross-side/startup/config/data/migration/package/deployment behavior, and the complete critical journey after the final fix. Maintain a matrix and justify exclusions.

---

## 10. User Simulation QA

The simulator must use isolated local/ephemeral/test or authorized staging environments; create fresh accounts through public registration/invitation/setup when supported; avoid database shortcuts that bypass onboarding/auth/permissions; use realistic data, timing, mistakes, personas, sessions, devices, reloads, reconnects, and restarts; verify cross-user/organization isolation, invitations, role changes, revocation, logout, expiry, denied actions, and relevant CRUD/archive/restore/search/filter/share/collaboration/notification flows; trigger invalid, duplicate, stale, interrupted, and recoverable failures; and visually judge every relevant screen for clarity, feedback, discoverability, consistency, accessibility, and ease of use.

Record exact steps, persona, expected/actual result, evidence, defects, retained state, and cleanup in testing docs. Never use production or real-user data without explicit same-task authorization and safeguards. Explore realistic adjacent use, not only the worker’s happy path.

---

## 11. QA defects and retesting

Every defect states ID/QA role, candidate/environment, severity, side/owner, criterion, persona/preconditions, exact reproduction, expected/actual result, automated and visual evidence, logs/artifacts, security/data/accessibility impact, and retest scope.

Severity: **Blocker** prevents startup/testing/migration/integration/release; **Critical** is a security breach, privilege bypass, data loss/corruption, unsafe operation, or unusable core flow; **High** breaks a major requirement/journey; **Medium** is material with limited impact/workaround; **Low** is minor correctness/polish/consistency/maintainability.

QA reports to the controller and does not fix production code while acting independently. After a fix, the worker revalidates and hands off; original QA retests the defect; invalidated adjacent scenarios rerun; broad changes receive system regression. Later changes invalidate affected prior passes.

---

## 12. Cross-side contracts

Establish one source of truth and owner for shared requests, responses, events, real-time messages, schemas, migrations, generated clients, serialization, auth, permissions, errors, versioning, compatibility, pagination, ordering, filtering, identifiers, time semantics, files, storage, protocols, platform APIs, feature flags, configuration, regeneration, startup, rollout, and rollback.

Every consuming side validates against the same candidate contract. Component passes do not equal integration success; start the combined system and test real cross-side success, failure, and denied journeys.

---

## 13. Controller monitoring and anti-stall

Run sanity checks after delegation, each material handoff, before `READY_FOR_QA`, after Blocker/Critical/repeated defects, around integration, after the final change, and before completion. Verify ownership, branches, progress, scope, architecture, role independence, evidence, tests, visual inspection, simulation, contracts, blockers, secret/data safety, docs, migrations, generated artifacts, config, and dependency waits.

If an agent makes no measurable progress across two feedback cycles, repeats unsupported assumptions, remains stuck without bounded investigation, or drifts, clarify, split, specialize, reassign, restart from the last verified state, or serialize conflict. Never allow silent stalls.

---

## 14. Autonomy, hard stops, and safety

Work autonomously within verified constraints and prefer safe reversible choices. Stop an affected workstream when unknowns materially affect architecture, schema/migration safety, security/privacy/auth, external contracts, destructive changes, production/real-user impact, deployment/rollback, publishing/signing/billing, required credentials/environments, or user-visible behavior without a safe default. Continue independent safe work.

Never perform destructive production commands, production deployment, credential rotation, real-data mutation, purchase, public publishing, or irreversible migration without explicit authorization and safeguards.

Protect secrets and sensitive data; do not rewrite user-owned secrets without authorization; validate untrusted input; enforce authoritative authorization; fail closed on unresolved identity/permission/tenancy/resource context; use isolated synthetic data; prevent test actions reaching real users/systems; sanitize evidence. Security findings return work to `QA_FAILED` and require retesting.

---

## 15. Validation truthfulness

Every agent separates commands run/not run, pass/fail/flaky/inconclusive results, manual checks completed/outstanding, evidence locations, verified facts, assumptions, and unknowns.

Do not call a flaky test passed because one retry succeeded. Do not disable, skip, loosen, delete, or mock away a meaningful test solely to obtain green output. Do not claim a build, migration, deployment, UI, integration, or user journey works unless it ran against the relevant candidate. If live execution is impossible, provide exact commands and leave the required gate unverified; an unverified mandatory gate prevents completion.

---

## 16. Mandatory repository documentation and memory

### 16.1 Required tree in every owned root

Every user-owned project/repository root, including an umbrella workspace and each nested independent repo, must contain:

```text
<root>/
  docs/
    self-learning.md
    codex.md
    investigations/
      <investigation>.md
    features/
      <primary-feature>.md
    user-stories/
      <primary-feature-or-journey>.md
    testing/
      <test-or-simulation-document>.md
```

At intake, inventory owned roots in scope and create missing items. Do not create them in dependency caches, vendored/generated code, or third-party repos. These four folders are the required one-level categories; place files directly in them by default.

Each nested repo documents all current truth it owns. The umbrella root documents the complete end-to-end product and cross-repo truth; it may link child framework detail but cannot omit product behavior, contracts, dependencies, integration, or user flows. Cross-repo work updates every affected repo and the umbrella in the same workstream. Stale docs are defects.

### 16.2 `docs/self-learning.md`

This is curated current-state repository memory, not a chronology or private chain-of-thought. The controller and relevant owner read it at each session start and update it throughout the session and before handoff/final response with durable verified learnings from inspection, implementation, failures, tests, QA, and live use.

Record concise facts about repository/ownership maps; authoritative files and conventions; verified setup/build/test/run/migration commands; prerequisites and environment quirks; integration/platform behavior; recurring failures and recovery; successful/rejected approaches; debugging clues; user preferences and terminology; test-fixture and visual/UX lessons; unresolved risks.

Identify scope, fact, evidence, implication, and last verification when useful. Append new facts, merge duplicates, edit refinements, and remove or replace disproven/stale facts. If no durable learning exists, do not invent one; note the review in `docs/codex.md`. Never store secrets, real credentials, personal data, raw private payloads, speculation, or hidden reasoning. Parent files hold cross-repo learning; child files hold local learning.

### 16.3 `docs/codex.md`

This is the canonical exhaustive Codex ledger. Do not create a second active root ledger unless stricter project rules require it. Preserve and consolidate/reference legacy ledgers without losing history.

The ledger is append-only. Every Codex session and delegated workstream appends an entry, including investigations, failed or blocked/no-op work, QA, fixes, reversions, migrations, docs-only work, and integration. Never delete, rewrite, reorder, or clean prior entries because later work supersedes them; append a correction/reversal referencing the original. Only accidental secret/sensitive-data exposure may be immediately redacted, with a visible redaction notice and incident entry.

One controller/designated recorder owns the ledger. Each entry must let a future agent understand exactly what happened without chat history and include:

```text
UTC time; session/task/workstream ID; user goal; agents/roles/sides;
branch/worktree and start/end revision; starting state and relevant prior entries;
scope/non-scope, criteria, decisions/reasons, chronology, failed approaches, deviations;
every file created/modified/deleted/renamed/generated/reverted;
all contract/schema/migration/dependency/config/environment/doc changes;
every command, result, failure/retry, and command not run with reason;
tests and validation; live/visual/accessibility/user-simulation steps and evidence;
personas, defects, fixtures/retained test data and safe credential references;
security/privacy/performance/compatibility/deployment/rollback/operations impact;
final state, risks, blockers, cleanup, and exact next steps.
```

Do not omit later-undone actions or fabricate detail. Link large raw artifacts with a complete summary. For nested-repo work, append a complete local entry to every touched repo and a complete aggregate umbrella entry covering child work, revisions, validation, integration, and outcome; a bare pointer is insufficient. Agents may search relevant entries instead of rereading the full ledger.

### 16.4 `docs/investigations/`

Create a report for every user-requested investigation, audit, root-cause analysis, spike, feasibility/security/performance/compatibility/UX review. Use a stable descriptive filename and date when needed. Include question, scope/non-scope, agents, date/revision, evidence/files, commands/tests, live/visual observations, findings, rejected hypotheses, risks, alternatives, conclusion/confidence, unresolved questions, and actions. Update while active; once concluded, preserve it and use an addendum/new report for materially later findings.

### 16.5 `docs/features/`

Group documentation by primary capability; keep smaller subfeatures and controls in the owning file rather than one file per button or vague scattering. Collectively document every repository-owned feature and behavior down to each relevant control, command, state, rule, and side effect. Update with code.

Each feature file covers as applicable:

- purpose/scope/terms, actors/roles/permissions, dependencies, entry points, navigation, screens, APIs/commands/events, and side ownership;
- every control/action: label/icon, location, visibility, enabled rules, input/output, confirmation, keyboard/accessibility behavior, and state change;
- happy, alternate, validation, error, loading, empty, partial, offline, stale, conflict, denied, retry, recovery, undo/restore, and destructive flows;
- data/defaults/constraints/state/order/time, persistence, audit, notifications, background work, integrations, and real-time behavior;
- responsive/platform/theme/localization and visual/UX expectations;
- security/privacy, limits/performance, observability, config, migration/compatibility, failure/operations;
- acceptance criteria, tests/evidence, limitations, related stories, and last verification.

Child docs are exhaustive for that side; umbrella docs are exhaustive for end-to-end behavior and cross-repo coordination with precise child links.

### 16.6 `docs/user-stories/`

These describe user/operator interaction and do not replace feature specs. Group by primary feature or journey with persona/role subsections. Cover every meaningful interaction, role difference, negative path, lifecycle transition, and edge case.

Each story/scenario records stable ID/title; persona/role, goal/motivation, permissions, preconditions, trigger; entry point and exact control/public interface; main flow and observable feedback/state; alternate/invalid/denied/empty/stale/conflict/timeout/offline/retry/recovery/cancel flows; data and notification/audit/integration/cross-side effects; accessibility/device/platform/localization/usability expectations; Given/When/Then criteria; linked features/tests/evidence/status. Include onboarding, returning use, administration, collaboration, restricted access, support/operator actions, and realistic misuse as applicable.

### 16.7 `docs/testing/`

This stores current reusable QA and simulation truth so another session can continue immediately. Use context-specific files such as `environments.md`, `accounts.md`, `organizations.md`, `fixtures.md`, `scenarios.md`, `simulation-state.md`, `known-failures.md`, or named organization simulations.

Record environment/URL/revision/startup/config/reset/seed/last verification; synthetic organizations, users/personas/roles, IDs, relationships, datasets, and provenance; account identifiers/status/role/org/credential reference/MFA/session/creation method; scenario progress, expected/actual, pass/fail/blocked, defects, retests; current checkpoint, running/retained state, cleanup, exact next action; browsers/devices/OS/viewports, accessibility/network/failure/load setup; and evidence or stable artifact paths. During long simulations update after every material checkpoint and before stopping.

Never commit production, real-user, third-party, reusable, or privileged secrets. Synthetic identifiers may be committed. Plaintext passwords are allowed only for disposable local/ephemeral accounts in an explicitly test-only ignored file such as `docs/testing/credentials.local.md`; ensure version-control exclusion. Committed docs store the credential reference, not password. Shared staging secrets use approved secret storage. Never use real personal, patient, payment, or confidential fixture data.

`testing/` records the current reproducible test world; `codex.md` records immutable work history.

### 16.8 Ownership and gates

Workers update feature/current-truth docs. QA supplies or updates testing state/evidence/defects. The controller reconciles cross-repo docs, self-learning, and ledgers while preventing concurrent writes.

A workstream cannot enter `READY_FOR_QA` with stale required feature/user-story/current-truth docs. A session cannot end without appending `docs/codex.md` and reviewing/updating `docs/self-learning.md`.

---

## 17. Completion gates

Only the controller may declare completion. After the final change:

1. Every criterion maps to implementation and evidence; every active side has a handoff.
2. Required build/format/lint/type/unit/integration/contract/migration/platform/e2e checks pass.
3. Every mandatory QA agent independently runs relevant tests and observes the live runtime; affected GUIs receive direct visual review.
4. User Simulation QA completes realistic account-based public journeys.
5. Combined cross-side integration and final regression pass.
6. Blocker/Critical/High defects are fixed and retested; Medium/Low are fixed or explicitly accepted outside scope.
7. Security-sensitive allowed and denied paths pass.
8. Migrations, generated artifacts, config, features, stories, testing state, self-learning, ledgers, and operations docs are synchronized.
9. Controller inspects final diff/evidence and all affected ledgers; no required check is unverified.

“Implementation finished,” “mostly passes,” “QA later,” “works on my side,” or visual review inferred from code are not completion.

---

## 18. Final controller report

State goal, agents/sides, major changes, commands/results, live surfaces, visual evidence, simulated personas/journeys, defects/resolution, integration/regression, migration/config/docs/deployment impact, limitations/blockers, and ledger/document paths. Exclude secrets, sensitive logs, hidden reasoning, and unverified claims.

---

## 19. Non-negotiable summary

1. `AGENTS.md` changes only on the user’s explicit current-task request; every authorized edit increments its version.
2. Executable work uses dedicated side workers plus independent System/Product and User Simulation QA.
3. Every QA agent runs tests and directly observes the live runtime; GUI approval requires visual inspection.
4. Worker -> QA -> defect -> fix -> retest continues until all gates pass; the controller monitors and intervenes on stalls/drift.
5. Every project/root and nested repo maintains its own required `docs/` memory, exhaustive current truth, test continuity, and append-only ledger.
6. Completion requires synchronized docs and integrated regression after the final change.
7. Never guess, fake validation, hide failures, weaken architecture, expose secrets, mutate real data unsafely, or silently downgrade the workflow.

---
