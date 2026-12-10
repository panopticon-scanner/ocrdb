# OCRDb Catalog — v0.7.0

457 finding types across 10 domains. Generated from `domains/` by `tools/build_catalog.py` — do not edit by hand. For a searchable view, open `build/ocrdb-0.7.0.html`.

**Severity** INFO · LOW · MEDIUM · HIGH · CRITICAL — the *typical* grade for the defect type, not a per-instance verdict. **character**: `defect` (absent) or `opportunity`.

## Domains

| Domain | Name | Entries |
|---|---|---:|
| [`ACC`](#acc--accessibility) | accessibility | 11 |
| [`AGT`](#agt--agentic-trust) | agentic-trust | 16 |
| [`ARC`](#arc--architecture) | architecture | 71 |
| [`COD`](#cod--correctness) | correctness | 99 |
| [`DAT`](#dat--data-and-persistence) | data-and-persistence | 27 |
| [`LNG`](#lng--language-and-internationalization) | language-and-internationalization | 9 |
| [`OPS`](#ops--production-readiness) | production-readiness | 9 |
| [`QAL`](#qal--quality-maintainability) | quality-maintainability | 51 |
| [`SEC`](#sec--security) | security | 87 |
| [`TST`](#tst--testing) | testing | 77 |

## ACC — accessibility

ACC (accessibility) covers user-facing defects that stop people using assistive technology (screen readers, keyboard-only navigation, reduced-motion settings) or with perceptual differences (colour vision, motion sensitivity) from perceiving or operating the UI, each tied to a WCAG success criterion. Choose ACC over QAL for any UI regression that is an assistive-technology defect (SCHEMA routing: ACC exclusively owns these); choose LNG instead when the problem is translation, locale formatting or text direction, even if the string is an aria-label or alt text. Look in A (semantics) for missing names and text alternatives and for control state or semantics that are missing or false, B (keyboard) for operability and visible focus, C (forms) for unlabeled inputs, D (live-regions) for unannounced runtime changes, E (contrast) for colour-only information, and F (motion) for animation that ignores user preference.

### ACC-A · semantics

Semantics: whether elements expose what assistive technology needs to announce them, chiefly an accessible name for controls and a text alternative for informational non-text content. Category 1 holds the missing-name code (ACC-A1A) and the missing-alternative code (ACC-A1B). Category 2 holds control state that is not exposed (ACC-A2A) and roles, states or references that are present but false (ACC-A2B).

**ACC-A1 · accessible-names**

An operable control (button, link, icon toggle) with no accessible name is ACC-A1A; an informational image, icon, chart or media item with no text alternative is ACC-A1B. Easy to confuse: an unlabeled form input is ACC-C1A, not ACC-A1A; a clickable div with no role is ACC-B1A even if it also lacks a name; a name that exists but is hardcoded outside the i18n layer is LNG-A1A. A control whose name is present but whose state is not exposed is ACC-A2A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ACC-A1A` | icon-only-control-missing-accessible-name | HIGH | — | — |
| `ACC-A1B` | non-text-content-missing-alternative | MEDIUM | — | — |

**ACC-A2 · state-and-semantics-fidelity**

A control whose pressed, selected, expanded, checked or current state is shown only visually is ACC-A2A; a role, state, property, id reference or name that is present but false is ACC-A2B. A2A is absence and A2B a wrong value. A missing name is ACC-A1A; state shown by colour alone to sighted users is ACC-E1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ACC-A2A` | control-state-not-exposed-programmatically | MEDIUM | — | — |
| `ACC-A2B` | aria-semantics-misrepresent-element | MEDIUM | — | — |

### ACC-B · keyboard

Keyboard: whether every control can be reached and operated without a pointer and whether the user can see where focus is. Category 1 holds the non-interactive-element-as-control code (ACC-B1A), the suppressed-focus-indicator code (ACC-B1B), and the native control taken out of keyboard reach (ACC-B1C).

**ACC-B1 · keyboard-operability**

A div/span (or other non-interactive element) wired as a control without role and keyboard handling is ACC-B1A; a focusable control whose focus outline is removed with no visible replacement is ACC-B1B. The test that separates them: if the element cannot receive or act on keyboard input it is B1A; if it can but focus is invisible it is B1B. A native control that merely lacks a name is ACC-A1A. A native or focusable control removed from the tab order or made pointer-only (tabindex=-1, hover-only, drag-only) is ACC-B1C: B1A is the wrong element, B1C the right element cut off from the keyboard.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ACC-B1A` | non-interactive-element-used-as-control | HIGH | — | — |
| `ACC-B1B` | focus-indicator-suppressed | MEDIUM | — | — |
| `ACC-B1C` | native-control-not-keyboard-operable | HIGH | — | — |

### ACC-C · forms

Forms: whether form fields expose their purpose to assistive technology through a programmatic label. Category 1 holds the unlabeled-input code (ACC-C1A).

**ACC-C1 · form-labeling**

A form input with no programmatically associated label (no <label for>, aria-label or aria-labelledby) is ACC-C1A, including a visible label that is not associated. A non-form control with no name is ACC-A1A; a validation error that appears but is never announced is ACC-D1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ACC-C1A` | input-missing-programmatic-label | MEDIUM | — | — |

### ACC-D · live-regions

Live regions: whether content that changes at runtime (errors, toasts, async results) is announced to screen-reader users. Category 1 holds the unannounced-status code (ACC-D1A).

**ACC-D1 · dynamic-announcements**

A dynamic status update rendered into the DOM with no aria-live or role=status/alert, and no focus move to it, is ACC-D1A. If the status is never rendered at all because the error was swallowed, that is a correctness defect (COD-B2C), not ACC; a field label missing from the start is ACC-C1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ACC-D1A` | dynamic-status-not-announced | MEDIUM | — | — |

### ACC-E · contrast

Contrast and perceivable distinction: whether information survives for users who cannot perceive colour differences. Category 1 currently holds only the colour-alone code (ACC-E1A); note there is no code yet for insufficient text or non-text contrast ratio despite the area name (see cross_domain_notes).

**ACC-E1 · perceivable-distinction**

Colour as the only cue for state, error, link or selection is ACC-E1A. An informational chart or icon that has no text alternative at all is ACC-A1B; low contrast ratio (WCAG 1.4.3/1.4.11) has no code in 0.6.0 and should not be forced into ACC-E1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ACC-E1A` | info-conveyed-by-color-alone | LOW | — | — |

### ACC-F · motion

Motion: whether animation and auto-playing movement respect the user's reduced-motion preference and can be stopped. Category 1 holds the reduced-motion code (ACC-F1A).

**ACC-F1 · motion-preferences**

Non-essential animation that ignores prefers-reduced-motion, or auto-playing motion with no pause control, is ACC-F1A. Flashing content (WCAG 2.3.1 seizure risk) has no code in 0.6.0 and is a different, more severe hazard; do not file it as ACC-F1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ACC-F1A` | motion-ignores-reduced-motion-preference | LOW | — | — |

## AGT — agentic-trust

AGT covers hazards that exist because an LLM agent is in the loop: untrusted content reaching the model's context (A), what the agent's tools are allowed to do (B), agent output trusted without verification (C), unchecked agent claims, verdicts and secret-bearing outputs (D), unbounded agent loops and spend (E), and data sent to a model provider (F). Choose SEC when the same defect would exist with no model involved (classic injection, credentials printed by ordinary code, missing authorization, ambient-authority mutation). Choose ARC when the defect is in the design of an enforcement control rather than in the agent's grant: a compensating control with a blind spot (ARC-F2A), a hook that cannot scope to an individual actor (ARC-F2B), a control that mis-parses input (ARC-F2C), or a control that fails open on misconfiguration (ARC-F2E). Choose OPS for generic resource overload, timeouts and retries.

### AGT-A · prompt-injection-surfaces

Untrusted content (reviewed files, issue and PR text, fetched web pages, tool results and MCP server responses, other agents' output) that reaches an agent's prompt or context. Category 1 splits by evidence: a demonstrated steering attempt or effect (AGT-A1A) versus exposure alone (AGT-A1B).

**AGT-A1 · injection-channels**

AGT-A1A needs demonstrated steering (an injection payload or its effect); AGT-A1B is the exposure precursor where untrusted content reaches the context with no steering shown. Untrusted text rendered unescaped into HTML or Markdown output, with no model involved, is SEC-B1C, not this category.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `AGT-A1A` | indirect-prompt-injection-untrusted-content-in-agent-context | HIGH | CWE-1427 | — |
| `AGT-A1B` | untrusted-content-in-agent-context | MEDIUM | CWE-1427 | — |

### AGT-B · tool-and-permission-scoping

What an agent is allowed to do: tool grants, write scope, approval gates, and the enforcement hooks that mediate tool calls. Category 1 is routed by what is absent: an incomplete control, a missing approval gate, a missing scope bound, or too many tools.

**AGT-B1 · authority-scope**

An existing control that misses a class of invocations is AGT-B1A; no human approval on a destructive action is AGT-B1B; a write tool that can act outside its intended path, repo or tenant is AGT-B1C; a tool set larger than the task needs is AGT-B1D. B1C and B1D are the pair most often confused (depth of one grant versus breadth of the set). A control that fails open when its own config is missing is ARC-F2E, one that mis-parses an invocation is ARC-F2C, and a hook that cannot tell actors apart is ARC-F2B. Ambient-authority mutation by ordinary code is SEC-C1D, and a non-agent shared guard that is too broad is COD-B1C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `AGT-B1A` | incomplete-mediation-coverage-gap | HIGH | CWE-863, CWE-284 | — |
| `AGT-B1B` | missing-approval-gate-for-destructive-action | HIGH | CWE-862 | — |
| `AGT-B1C` | unscoped-write-authority | HIGH | CWE-284 | — |
| `AGT-B1D` | overbroad-tool-grant | MEDIUM | CWE-269 | — |

### AGT-C · output-trust-boundaries

Trust boundaries on agent-produced or agent-adjacent output: fields, files, mappings and free text that the pipeline accepts as trusted without verifying them. Category 1 is routed by what is trusted: a self-asserted field, a whole record from an undeclared source, a mapping rebuilt from external text, or leniently parsed prose.

**AGT-C1 · unverified-trust**

An agent-authored record that asserts its own trust fields (corroborated, source, cvss) is AGT-C1A; output from an undeclared source that is detected but still merged is AGT-C1B; a trust mapping rebuilt from unauthenticated external text (issue bodies) is AGT-C1C; leniently parsed free-text LLM output that drives a control decision is AGT-C1D. C1A and C1D are easy to confuse: C1A is a structured field that claims trust, C1D is unvalidated parsing of prose.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `AGT-C1A` | self-asserted-trust-metadata-spoofing | HIGH | CWE-290, CWE-345, CWE-807 | — |
| `AGT-C1B` | findings-from-undeclared-source-merged-despite-flagging | MEDIUM | CWE-693 | — |
| `AGT-C1C` | unauthenticated-external-data-rebuilds-trust-mapping | MEDIUM | CWE-345, CWE-290 | — |
| `AGT-C1D` | unstructured-llm-output-trusted-for-control-decision | MEDIUM | CWE-345 | — |

### AGT-D · autonomy-and-oversight

Oversight of what an agent claims, decides, or emits: reported actions that never happened, secrets the agent writes into its outputs, and verifier verdicts that carry unchecked authority. Category 1 points at those three codes.

**AGT-D1 · verifier-and-action-integrity**

A reported action or result that the execution record does not support, accepted unchecked, is AGT-D1A; a secret written by the agent into a persisted or published output is AGT-D1B; one verifier's verdict that can override other evidence alone is AGT-D1C. A leniently parsed verdict is AGT-C1D, not D1C; a secret sent to the provider in a prompt is AGT-F1A, not D1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `AGT-D1A` | agent-confabulated-action | HIGH | — | — |
| `AGT-D1B` | secret-materialized-into-agent-output | HIGH | CWE-532 | — |
| `AGT-D1C` | single-verifier-unilateral-override-authority | MEDIUM | CWE-863 | — |

### AGT-E · resource-and-cost-safety

Termination and spend bounds on agent runs. Category 1 splits a loop that may never end from a run that ends but has no cap on tool calls, tokens, or cost.

**AGT-E1 · budget-and-loops**

No iteration cap, deadline or independent termination condition is AGT-E1A; a terminating run with no cap on total tool calls, tokens or spend is AGT-E1B. Generic unbounded memory, connection or CPU use is OPS-D1A; retries with no backoff are OPS-A1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `AGT-E1A` | unbounded-agent-loop | HIGH | CWE-834 | — |
| `AGT-E1B` | unbounded-tool-call-budget | MEDIUM | — | — |

### AGT-F · data-egress

Data the agent sends out of the trust boundary to a model provider in prompts, context, or tool results. Category 1 holds the provider-egress code.

**AGT-F1 · provider-egress**

Sensitive data in a prompt or context sent to a third-party provider is AGT-F1A. A secret the agent writes into its own report, comment or commit is AGT-D1B; secrets or PII written to logs by ordinary code are SEC-B2B or SEC-B4A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `AGT-F1A` | sensitive-data-sent-to-model-provider | MEDIUM | CWE-200 | — |

## ARC — architecture

ARC covers structure: where a responsibility lives, whether two specifications agree with each other (code vs code, doc vs code, schema vs producer, docs vs the repository's actual layout), and whether declared gates and enforcement are wired and fail closed. Choose ARC when the fix is structural (a new owner, boundary, contract or gate) or when two specs disagree; choose COD when one instance breaks a contract or gives a wrong result, QAL for a per-instance smell or inert staleness, OPS for runtime error-swallowing or a self-inflicted operational failure (a deliberate fail-open design decision stays ARC), and SEC/AGT when the finding is the exploitable flaw itself rather than the architecture around it. Look in A (module boundaries and ownership), B (packaging and images), C (CI/CD gating), D (contracts and interfaces), E (configuration), F (enforcement and fail-open), G (documentation integrity).

### ARC-A · module-boundaries

Module boundaries: how code is divided into units, who owns each rule, constant or registry, and how units depend on each other. Use A1 for cohesion, A2 for coupling, A3 and A5 for duplication and missing canonical owners, and A4 for consistency across implementations of a shared extension point. A per-instance copy-paste fixable in place is QAL-D1x, not A.

**ARC-A1 · cohesion**

Cohesion: ARC-A1A when one rule is scattered across many units with no owner, ARC-A1B when one module holds many unrelated jobs, ARC-A1C when one function mixes separable concerns. A long function with a single concern is QAL-H1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-A1A` | fragmented-logic-no-single-owner | MEDIUM | CWE-710 | — |
| `ARC-A1B` | mixed-responsibility-module | MEDIUM | CWE-1120 | — |
| `ARC-A1C` | monolithic-function-mixed-concerns | MEDIUM | CWE-1120 | — |

**ARC-A2 · coupling**

Coupling: ARC-A2A for cyclic or import-order dependencies, ARC-A2B when producer and consumer share a grammar defined only by a parser, ARC-A2C for sys.path hacks standing in for a package layout (test-suite form TST-G1A; per-instance QAL-F1A), ARC-A2D for a public surface that leaks internals.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-A2A` | circular-or-load-order-coupling | MEDIUM | CWE-1047 | — |
| `ARC-A2B` | hidden-contract-via-informal-parsing | MEDIUM | CWE-1008, CWE-710 | — |
| `ARC-A2C` | unpackaged-module-resolution-hack | MEDIUM | CWE-710 | — |
| `ARC-A2D` | leaky-module-interface | LOW | CWE-1061 | — |

**ARC-A3 · duplication**

Duplication with a structural gap, where the fix must create a shared home: ARC-A3A for business logic with no shared module, ARC-A3B for a configuration or mapping table defined in several places. A scalar constant with no canonical owner is ARC-A5A and a mechanically derivable copy is ARC-A5B; per-instance duplicates fixable in place are QAL-D1A/QAL-D1B/QAL-D1C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-A3A` | duplicated-business-logic-without-shared-module | MEDIUM | CWE-1041 | — |
| `ARC-A3B` | duplicated-configuration-or-mapping-table | LOW | CWE-1041 | — |

**ARC-A4 · extension-point-consistency**

Extension-point consistency: ARC-A4A for an outlier adapter that breaks the siblings' convention (declared-protocol violations are COD-D3B), ARC-A4C for a hand-kept shadow registry with no enforced parity (retired-but-registered is QAL-E2B), and ARC-A4D for silently ignoring an unregistered key (compare ARC-F2D, COD-C3B).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-A4A` | adapter-implementation-inconsistency | MEDIUM | CWE-710 | — |
| `ARC-A4C` | shadow-registry-without-enforced-parity | MEDIUM | CWE-710 | — |
| `ARC-A4D` | silent-failure-on-unrecognized-extension | MEDIUM | CWE-390, CWE-392 | — |

**ARC-A5 · canonical-ownership**

Canonical ownership: ARC-A5A for a constant with no authoritative owner (per-instance is QAL-D1B), ARC-A5B for a structure kept by hand though it could be derived. Check ARC-A3B and ARC-A2B before choosing.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-A5A` | non-canonical-constant-duplication | LOW | — | opportunity |
| `ARC-A5B` | redundant-derived-structure | LOW | — | opportunity |

### ARC-B · dependency-and-build-architecture

Dependency and build architecture: whether the packaging manifest describes an installable project and whether container images are designed well. Use B1 for manifests and install mechanics and B3 for image and environment design. Pinning, integrity and supply-chain risk belong to SEC-E.

**ARC-B1 · packaging-metadata**

Packaging metadata: ARC-B1A for undeclared runtime dependencies, ARC-B1D for a missing build-system declaration, ARC-B1C for stale manifest URLs (doc/code URLs are QAL-C1A), ARC-B1E for lint config that disables its own rule, and ARC-B1F for install paths that bypass the package manager.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-B1A` | missing-dependency-manifest-declarations | MEDIUM | — | — |
| `ARC-B1C` | stale-project-metadata-urls | MEDIUM | CWE-1059 | — |
| `ARC-B1D` | incomplete-build-system-declaration | LOW | — | — |
| `ARC-B1E` | self-contradictory-lint-configuration | LOW | CWE-710 | — |
| `ARC-B1F` | nonstandard-install-mechanism-bypasses-package-manager | INFO | — | — |

**ARC-B3 · container-image-design**

Container image and environment design: ARC-B3A when tested and shipped environments differ (per-host config parity is ARC-E3C), ARC-B3B for one image holding many unrelated toolchains, and ARC-B3C for images built FROM another mutable in-repo image. Container privilege is SEC-C1A/SEC-C1E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-B3A` | divergent-execution-path-across-environments | MEDIUM | — | — |
| `ARC-B3B` | monolithic-multi-toolchain-image | MEDIUM | — | — |
| `ARC-B3C` | circular-build-dependency | LOW | CWE-1047 | — |

### ARC-C · ci-cd-pipeline-architecture

CI/CD pipeline architecture: whether the pipeline gates on the right signal, covers the right inputs, and surfaces its own failures. Use C1 for what a gate checks and when it runs, and C2 for failures the pipeline hides. Test-quality defects inside the suite are TST; supply-chain pinning is SEC-E2x.

**ARC-C1 · pipeline-gating**

Pipeline gating: ARC-C1A when a gate bypasses the project's verdict model, ARC-C1B when trigger paths miss consumed inputs, ARC-C1D when lint globs exclude in-scope code, ARC-C1C when integration tests never run against real tools (mocked/absent tests are TST-A3A), ARC-C1E for a missing least-privilege permissions block, and ARC-C1F when generated artifacts are never regenerated and diffed.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-C1A` | ci-gate-bypasses-domain-verdict-model | HIGH | CWE-693 | — |
| `ARC-C1B` | ci-trigger-path-filter-incomplete | MEDIUM | — | — |
| `ARC-C1C` | untested-integration-path-in-ci | MEDIUM | — | — |
| `ARC-C1D` | ci-lint-gate-scope-gap | LOW | — | — |
| `ARC-C1E` | inconsistent-workflow-permissions-scoping | LOW | CWE-732 | — |
| `ARC-C1F` | generated-artifact-drift-unverified-in-build | MEDIUM | — | — |

**ARC-C2 · failure-handling**

Failure handling: ARC-C2A when a failing step silently falls back to another path, ARC-C2B when a step simply ignores its own failure. Scan tools that silently lose coverage are SEC-G2B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-C2A` | silent-fallback-masks-pipeline-failure | LOW | CWE-390 | — |
| `ARC-C2B` | swallowed-ci-step-failure | INFO | CWE-392 | — |

### ARC-D · contracts-and-interfaces

Contracts and interfaces: agreement between schemas, specs, prompts, CLIs and the code that produces or consumes them. Use D1 when an implementation or identity drifts from its schema, D2 when a contract is incomplete or ambiguous, and D3 when a referenced artifact is missing. When one output instance is rejected or wrong, route to COD-C3x/COD-D1x instead.

**ARC-D1 · schema-implementation-drift**

Schema-implementation drift: ARC-D1B for wholesale doc-vs-schema divergence (field-level is COD-D1A/COD-D1D), ARC-D1D for one id format specified differently across artifacts (COD-D1B when live output is rejected), ARC-D1A for lossy producer/recovery round trips, ARC-D1C for unstable fingerprints, ARC-D1E for one fact derived independently without reconciliation, and ARC-D1F for unversioned inter-phase artifacts (persisted formats are DAT-F2A).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-D1A` | lossy-round-trip-between-producer-and-recovery-path | HIGH | CWE-436 | — |
| `ARC-D1B` | report-contract-out-of-sync-with-schema | HIGH | CWE-1059, CWE-436 | — |
| `ARC-D1C` | fingerprint-identity-instability | MEDIUM | CWE-436 | — |
| `ARC-D1D` | id-format-schema-mismatch | MEDIUM | CWE-436 | — |
| `ARC-D1E` | redundant-independent-derivation-of-shared-fact | MEDIUM | CWE-1041 | — |
| `ARC-D1F` | unversioned-inter-phase-data-contract | LOW | — | — |

**ARC-D2 · contract-completeness**

Contract completeness: ARC-D2A for systemic CLI contract drift (one unimplemented flag is COD-D2B, stale flag docs are QAL-C2C), ARC-D2E for a required field no producer emits vs ARC-D2D for an optional field never populated, ARC-D2F for undefined terms, ARC-D2C for agents sharing state with no coordination contract, and ARC-D2B for equivalent inputs handled differently.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-D2A` | cli-interface-contract-drift | HIGH | CWE-1059 | — |
| `ARC-D2B` | inconsistent-handling-of-equivalent-edge-case-inputs | MEDIUM | CWE-436 | — |
| `ARC-D2C` | missing-coordination-contract-between-agents | MEDIUM | CWE-662 | — |
| `ARC-D2D` | orphaned-schema-field-never-populated | MEDIUM | — | — |
| `ARC-D2E` | required-field-never-emitted-by-producer | MEDIUM | CWE-436 | — |
| `ARC-D2F` | undefined-or-ambiguous-spec-terminology | MEDIUM | CWE-1059 | — |

**ARC-D3 · missing-referenced-artifacts**

Missing referenced artifacts: ARC-D3A when code or build references an absent file and something breaks, ARC-D3B when docs assert a structural artifact the repo lacks. A drifted path pointer that breaks nothing is QAL-C1C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-D3A` | missing-referenced-file | HIGH | — | — |
| `ARC-D3B` | documented-artifact-not-present-in-repo | MEDIUM | CWE-1059 | — |

### ARC-E · configuration-architecture

Configuration architecture: hardcoded values that should be configuration, implicit or global state, and configuration models too complex to reason about. Use E1 for hardcoding, E2 for implicit and global state, and E3 for configuration-model complexity and parity. Config-loader fail-direction bugs are COD-B1A; startup validation is OPS-C1A.

**ARC-E1 · hardcoded-values**

Hardcoded values: ARC-E1A for machine-specific absolute paths in shipped source (fixture data is TST-E2C), ARC-E1B for a path tied to one run or date, and ARC-E1C for one identifier hardcoded independently in several modules (a single stale URL is QAL-C1A or ARC-B1C).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-E1A` | hardcoded-absolute-path-in-source | HIGH | CWE-547 | — |
| `ARC-E1B` | hardcoded-environment-specific-artifact-path | HIGH | CWE-547 | — |
| `ARC-E1C` | hardcoded-identifier-scattered-across-modules | MEDIUM | CWE-547 | — |

**ARC-E2 · implicit-and-global-state**

Implicit and global state: ARC-E2A for durable records kept in a disposable location, ARC-E2B for global writes in a project-scoped model, ARC-E2C for a documented runtime precondition nothing checks (compare ARC-F1E), and ARC-E2D for silent config auto-discovery (compare QAL-C2F).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-E2A` | durable-state-in-ephemeral-scratch-location | MEDIUM | — | — |
| `ARC-E2B` | global-scope-write-conflicts-with-project-scoped-model | MEDIUM | — | — |
| `ARC-E2C` | implicit-runtime-contract-unenforced | MEDIUM | — | — |
| `ARC-E2D` | implicit-config-discovery-action-at-a-distance | LOW | — | — |

**ARC-E3 · config-model-complexity**

Config-model complexity: ARC-E3A for config axes whose cross-product is never enumerated or validated, ARC-E3C for per-host config that lacks parity across hosts (CI-vs-image environment divergence is ARC-B3A), and ARC-E3B for a peer component lacking reference material its siblings have (an incomplete docs inventory is ARC-G1C).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-E3A` | orthogonal-config-axes-increase-complexity | MEDIUM | CWE-1120 | — |
| `ARC-E3B` | asymmetric-domain-coverage-across-artifacts | LOW | — | — |
| `ARC-E3C` | cross-host-config-parity-gap | LOW | — | — |

### ARC-F · enforcement-and-security-boundary

Enforcement and security boundary: the architecture of gates, guards and policies. Did enforcement happen, did it cover the right scope, and which way does it fail? Use F1 when a stated policy or authorization is not enforced or is enforced on stale data, and F2 for controls that fail open or have blind spots. A control that misses a whole class of agent invocations is AGT-B1A; an exploit primitive is SEC.

**ARC-F1 · enforcement-gap**

Enforcement gaps: ARC-F1E when a documented policy has no code enforcing it (an unchecked environmental precondition such as the working directory is ARC-E2C), ARC-F1A when enforcement trusts a stale flag, ARC-F1C when only some sibling scripts check authorization, ARC-F1B when audit accounting skips in-scope actors, and ARC-F1D when a batch operation has no recovery path for a mid-batch failure (a non-atomic compound operation is COD-F1A).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-F1A` | enforcement-relies-on-stale-flag-not-live-verification | HIGH | CWE-367, CWE-693 | — |
| `ARC-F1B` | audit-accounting-excludes-in-scope-actors | MEDIUM | CWE-778 | — |
| `ARC-F1C` | inconsistent-authorization-gate-across-sibling-scripts | MEDIUM | CWE-862 | — |
| `ARC-F1D` | partial-batch-operation-lacks-failure-recovery-path | MEDIUM | CWE-755 | — |
| `ARC-F1E` | policy-or-verdict-not-enforced-by-code | MEDIUM | CWE-693 | — |

**ARC-F2 · fail-open-defaults**

Fail-open defaults and control blind spots: ARC-F2E when a security control permits because its own config is missing or malformed, ARC-F2D when a non-enforcement component skips malformed input (config-loader form COD-B1A, scan-tool form SEC-G2B), ARC-F2C when a control mis-parses an input shape, ARC-F2A when a compensating control exempts the critical scope, ARC-F2B when a hook cannot tell actors apart, and ARC-F2G for structurally overbroad catches (security swallow SEC-F1B, single unchecked failure COD-B2C).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-F2A` | compensating-control-has-scope-blind-spot | HIGH | CWE-693 | — |
| `ARC-F2B` | enforcement-hook-cannot-scope-to-individual-actor | HIGH | CWE-284 | — |
| `ARC-F2C` | security-control-assumes-undocumented-input-shape | HIGH | CWE-20 | — |
| `ARC-F2D` | component-fails-open-on-malformed-input | MEDIUM | CWE-636 | — |
| `ARC-F2E` | security-control-fails-open-on-misconfiguration | MEDIUM | CWE-636, CWE-280 | — |
| `ARC-F2G` | overbroad-exception-handling-masks-errors | LOW | CWE-396 | — |

### ARC-G · documentation-and-spec-integrity

Documentation and spec integrity at the repository level: docs that disagree with code or CI, design docs whose lifecycle state is unclear, and the repository's own meta-configuration. Use G1 for disagreements between sources, G2 for superseded or drifted design docs, and G3 for repo hygiene. A single document contradicting itself is QAL-C2B; inert stale pointers are QAL-C1x.

**ARC-G1 · doc-reality-drift**

Doc-reality drift: ARC-G1B when two sources of truth for one fact diverge, ARC-G1A when contributor instructions differ from CI, and ARC-G1C when reference docs omit existing components (a capability with no docs at all is COD-D2D).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-G1A` | contributor-instructions-diverge-from-ci | MEDIUM | CWE-1059 | — |
| `ARC-G1B` | divergent-duplicate-source-of-truth | MEDIUM | CWE-1059 | — |
| `ARC-G1C` | reference-documentation-incomplete | LOW | CWE-1059 | — |

**ARC-G2 · design-doc-lifecycle**

Design-doc lifecycle: ARC-G2A for a superseded doc with no deprecation marker, ARC-G2B for a doc still presented as current that has drifted from what was delivered.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-G2A` | superseded-doc-without-deprecation-marker | MEDIUM | CWE-1059 | — |
| `ARC-G2B` | design-doc-drifts-from-delivered-scope | LOW | CWE-1059 | — |

**ARC-G3 · repo-hygiene-and-meta-config**

Repo hygiene and meta-config: ARC-G3B for files tracked against the repo's own ignore rules. A tracked file that leaks a secret is SEC-B3A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `ARC-G3B` | tracked-file-violates-own-gitignore-rule | LOW | — | — |

## COD — correctness

COD (correctness) is the home for an instance that produces a WRONG RESULT, crashes, hangs, or breaks a contract at runtime: memory and bounds errors, unchecked failures, wrong parsing or value mapping, schema-vs-output mismatches, control-flow and ordering mistakes, races and async misuse, numeric/time/encoding errors, and expression mistakes (a wrong operand, a dropped result, a reversed, constant or misgrouped condition). Choose ARC instead when two specifications disagree with each other or the defect is structural (ARC-D*, ARC-F2*, ARC-G1*), QAL when the problem is inert staleness or readability with no wrong behavior (QAL-C*, QAL-E*), DAT when the wrong state is in a database or durable file (DAT-D*, DAT-F*), SEC when the input is attacker-reachable and the harm is exploitation (SEC-F1A, SEC-D1C), OPS when the failure is a capacity, timeout, or telemetry gap in production operation (OPS-A1A, OPS-D1A, OPS-E1A), and TST when the defect lives in test code. Look in A for leaks and bounds, B for guards and swallowed failures, C for value mapping and parsing, D for schema/doc/interface contracts, E for loop and ordering logic, F for concurrency and async, G for time, numbers, encoding and units, H for wrong operands and wrong conditions within one expression.

### COD-A · resource-lifecycle

Resource lifecycle and memory/bounds safety: a handle, allocation or paired state change that is not released on every path, or an object used after release (A1), and an access outside a buffer or sequence's bounds or into the wrong sequence (A2). A leak or out-of-bounds access in test code is TST (TST-D1B, TST-B3A); capacity exhaustion under load with no cap is OPS-D1A.

**COD-A1 · handle-and-timing-safety**

Release and lifetime: COD-A1A is the product-code file-handle leak, COD-A1C a heap or native allocation not freed on some path, COD-A1D an object used after it was freed or destroyed, COD-A1E a paired operation (push/pop, set/clear, enter/leave) left open on some path. The test-code form of A1A is TST-D1B, and operational overload is OPS-D1A. A1C is memory, A1E is state; an iterator invalidated inside its own loop is COD-E1F rather than A1D.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-A1A` | unclosed-file-handle-leak | MEDIUM | CWE-772 | — |
| `COD-A1C` | heap-or-native-allocation-leaked | MEDIUM | CWE-401 | — |
| `COD-A1D` | use-after-free-or-dangling-reference | HIGH | CWE-416 | — |
| `COD-A1E` | paired-acquire-release-unbalanced-on-some-path | MEDIUM | CWE-460 | — |

**COD-A2 · bounds-and-indexing-safety**

Bounds and indexing: COD-A2A is a write past a fixed buffer (memory corruption), COD-A2B an off-by-one index, COD-A2C a read of an absent index or an empty sequence. Choose A2A only for a WRITE that can corrupt memory; a crash on a bad index is A2C (or SEC-F1A when the input is attacker-supplied). COD-A2D is an index computed on one sequence and applied to a differently ordered or filtered one: in bounds, wrong element.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-A2A` | unbounded-buffer-write | CRITICAL | CWE-787, CWE-120 | — |
| `COD-A2B` | off-by-one-argument-index-error | MEDIUM | CWE-193 | — |
| `COD-A2C` | unchecked-index-or-empty-sequence-access | MEDIUM | CWE-129 | — |
| `COD-A2D` | index-applied-to-different-sequence | MEDIUM | — | — |

### COD-B · defensive-checking-discipline

Defensive checks: guards that grant too much (B1) and failures that are unchecked, misreported, or silently degrade results (B2). A security-relevant swallow is SEC-F1B, an overbroad catch clause ARC-F2G, a security control that degrades to permit ARC-F2E, and an unlogged runtime swallow OPS-E1A.

**COD-B1 · guard-and-permission-scope**

Guard and permission scope: COD-B1A is a config loader that defaults to permissive on missing or corrupt config; COD-B1C is a shared guard whose computed allowed set is too broad. B1A is easy to confuse with ARC-F2E (the enforcement control itself fails open); B1C with AGT-B1C/AGT-B1D (agent tool grants) and ARC-F2B (a hook that cannot tell actors apart).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-B1A` | fail-open-on-missing-or-corrupt-config | HIGH | CWE-636 | — |
| `COD-B1C` | overly-broad-permission-scope-in-shared-guard | MEDIUM | CWE-284 | — |

**COD-B2 · silent-failure-and-diagnostics**

Silent failure and diagnostics: COD-B2C is the default home for an unchecked auxiliary failure that leaves wrong or missing data; COD-B2A a null that crashes downstream; COD-B2B an error message that blames the wrong cause; COD-B2D a transformed result not re-checked against its constraint; COD-B2E truncation with no warning; COD-B2F unguarded Web Storage access; COD-B2G an in-memory change never persisted while success is reported. B2C, B2D and B2E are the easiest to confuse: unchecked call, unchecked output, and cut-off output. A component that deliberately skips malformed input is ARC-F2D.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-B2A` | unguarded-null-crashes-downstream | MEDIUM | CWE-476 | — |
| `COD-B2B` | error-message-misattributes-root-cause | LOW | — | — |
| `COD-B2C` | missing-error-handling-around-auxiliary-load | LOW | CWE-755 | — |
| `COD-B2D` | result-not-revalidated-after-transform | LOW | — | — |
| `COD-B2E` | silent-truncation-without-warning | LOW | — | — |
| `COD-B2F` | unguarded-web-storage-access | LOW | CWE-755 | — |
| `COD-B2G` | in-memory-change-never-persisted | MEDIUM | — | — |

### COD-C · tool-adapter-normalization

Value mapping, parsing and matching. The area began with adapting one tool's or source's output into another's model and now also holds the general forms: grade fields mapped wrongly (C1), parsing, pattern matching and record selection (C2), output that does not conform to its own contract (C3), embedded literals and named references that are broken or ambiguous (C4), and empty, absent, falsy and default values given the wrong meaning (C5). Two specifications disagreeing is ARC; adapter inconsistency with siblings is ARC-A4A.

**COD-C1 · severity-confidence-conflation**

Severity/grade mapping: COD-C1A conflates confidence with severity (one source value feeds both fields), COD-C1B ignores the source's value and hardcodes one. An unmapped value silently falling back to a default is COD-C3B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-C1A` | analyzer-confidence-conflated-with-severity | HIGH | — | — |
| `COD-C1B` | severity-hardcoded-ignoring-tool-value | HIGH | — | — |

**COD-C2 · parsing-and-selection-logic**

Parsing and selection: COD-C2A picks the wrong input file, COD-C2B loses state between lifecycle phases, COD-C2C has a regex that rejects a valid variant, COD-C2D fails a lookup because an identifier is not normalized. C2D and COD-G3D (Unicode normalization) overlap; C2C and COD-D1B (schema stricter than producer) overlap when the regex is a validator. COD-C2E is a pattern built wrongly (anchors, escaping, ranges), COD-C2F a raw prefix or substring match that accepts a sibling value, COD-C2G a selection missing a scope or join predicate. C2C is a well-built pattern that is too narrow and C2E a malformed one; C2F is the false-positive mirror of C2D; C2G with an exploitable ownership gap is SEC-C1F.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-C2A` | incorrect-source-file-selection-heuristic | HIGH | CWE-706 | — |
| `COD-C2B` | instance-state-not-propagated-through-lifecycle | MEDIUM | — | — |
| `COD-C2C` | regex-rejects-valid-input-variant | MEDIUM | — | — |
| `COD-C2D` | unnormalized-identifier-causes-lookup-mismatch | MEDIUM | CWE-706 | — |
| `COD-C2E` | match-pattern-metacharacters-or-anchors-mishandled | MEDIUM | CWE-185 | — |
| `COD-C2F` | prefix-or-substring-match-without-boundary | MEDIUM | — | — |
| `COD-C2G` | selection-missing-scope-or-join-predicate | MEDIUM | — | — |

**COD-C3 · output-conformance-gaps**

Output conformance: COD-C3A emits a required field missing or empty, COD-C3B has an incomplete lookup table with a silent fallback, COD-C3C emits a non-standard key that downstream drops. A mapping that is sparse by design and only undocumented is QAL-C2F; a spec that never tells the producer to emit the field is ARC-D2E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-C3A` | required-output-field-missing-or-empty | HIGH | — | — |
| `COD-C3B` | incomplete-lookup-catalog-silent-fallback-gap | MEDIUM | CWE-1059 | — |
| `COD-C3C` | nonstandard-key-silently-dropped-downstream | LOW | — | — |

**COD-C4 · literal-and-reference-integrity**

Literal and reference integrity: COD-C4A is an embedded fragment in another language (SQL, CSS, a header or policy value, JSON or YAML, a template tag) with a syntax error, COD-C4B a string or declarative reference that is misspelled and silently matches nothing, COD-C4C one key defined twice with conflicting contents where one silently wins. A code-level identifier or member that is not bound is COD-D3D, whether it raises or resolves to undefined or None; broken placeholders in a translation are LNG-D2A; identical duplicates with no behavioural effect are QAL-D1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-C4A` | malformed-embedded-language-literal | MEDIUM | — | — |
| `COD-C4B` | misspelled-reference-resolves-to-nothing | MEDIUM | — | — |
| `COD-C4C` | duplicate-key-with-conflicting-definitions | MEDIUM | — | — |

**COD-C5 · absence-and-default-semantics**

Absent versus default values: COD-C5A is an empty or absent restriction read as everything (or nothing) against its intent, COD-C5B a legitimate falsy value treated as absent or a presence test standing in for the value, COD-C5C a default written over a value the user saved. A security control that fails open on missing config is ARC-F2E; null and absent taking different undocumented paths is ARC-D2B; a mutation that is never saved is COD-B2G.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-C5A` | empty-restriction-wrong-semantics | MEDIUM | — | — |
| `COD-C5B` | presence-conflated-with-truthiness | MEDIUM | — | — |
| `COD-C5C` | stored-value-overwritten-by-default | MEDIUM | — | — |

### COD-D · interface-contract-drift

Interface contracts that runtime behavior violates: schemas versus actual values (D1), documentation versus implementation where a user following the docs breaks (D2), type, name or protocol mismatches across a call boundary (D3), and functions that ignore or mutate what their callers pass them (D4). Per the routing rule, spec-vs-spec disagreement is ARC (ARC-D1B, ARC-G1B) and inert doc staleness is QAL (QAL-C2C).

**COD-D1 · schema-definition-drift**

Schema definition drift at the field level: COD-D1A value outside its enum, COD-D1B validator stricter than the producer, COD-D1C records in one array with different shapes, COD-D1D schema omits a documented-required field. Wholesale divergence is ARC-D1B; an id format specified differently across artifacts is ARC-D1D.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-D1A` | schema-enum-incomplete-vs-actual-values | HIGH | — | — |
| `COD-D1B` | schema-pattern-stricter-than-producer-output | HIGH | — | — |
| `COD-D1C` | inconsistent-record-shape-across-array | MEDIUM | — | — |
| `COD-D1D` | schema-omits-documented-required-fields | MEDIUM | — | — |

**COD-D2 · doc-implementation-divergence**

Docs versus implementation: COD-D2B a documented feature that does not exist, COD-D2C specification documents that contradict, COD-D2D an implemented capability missing from docs. When the flag exists and only its docs are stale or under-cover it, that is QAL-C2C, not D2B or D2D. Two disagreeing specs are ARC-G1B, a superseded spec with no marker is ARC-G2A, and one self-contradicting document is QAL-C2B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-D2B` | documented-feature-or-flag-not-implemented | HIGH | — | — |
| `COD-D2C` | self-contradicting-specification-documents | HIGH | — | — |
| `COD-D2D` | implemented-capability-missing-from-docs | MEDIUM | — | — |

**COD-D3 · boundary-type-and-protocol-mismatch**

Boundary type and protocol: COD-D3A calls an external API with the wrong parameter shape, COD-D3B an adapter that does not satisfy its declared interface, COD-D3C one field emitted with different types across paths. D3C versus COD-D1C: one field's type versus a whole record's shape. COD-D3D is a name or member not bound on a reachable path, COD-D3E an in-repository call with the wrong argument type, count or keyword, COD-D3F a misreading of what a library returns, COD-D3G an equality, hash or ordering implementation that breaks its language contract. D3A is input to an external API and D3F output from one; a misspelled string reference that silently matches nothing is COD-C4B, not D3D.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-D3A` | external-api-invoked-with-wrong-parameter-shape | HIGH | CWE-628 | — |
| `COD-D3B` | adapter-violates-declared-protocol-interface | MEDIUM | CWE-573 | — |
| `COD-D3C` | inconsistent-field-type-across-boundary | MEDIUM | CWE-704 | — |
| `COD-D3D` | unbound-name-or-member-reference | MEDIUM | — | — |
| `COD-D3E` | call-site-type-or-arity-mismatch | MEDIUM | — | — |
| `COD-D3F` | library-return-contract-misread | MEDIUM | — | — |
| `COD-D3G` | inconsistent-equality-hash-or-ordering-contract | MEDIUM | CWE-697 | — |

**COD-D4 · parameter-handling**

Parameter handling: COD-D4A is a parameter or option that is accepted but never applied, COD-D4B a function that mutates a value its caller or another consumer owns. A documented feature with no implementation is COD-D2B; a setting with no consumer anywhere is QAL-E1A; leftover per-iteration state is COD-E1E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-D4A` | accepted-parameter-or-option-never-applied | MEDIUM | — | — |
| `COD-D4B` | caller-owned-value-mutated-in-place | LOW | — | — |

### COD-E · control-flow-and-execution-order

Control flow and execution order: loops and shortcuts that drop, skip, repeat or never finish work (E1), code that runs in the wrong place, order, or context (E2), branch structures that leave inputs or required work unhandled (E3), and accumulation and identity mistakes in sequential code (E4). A test-discovery gap is TST-C1A; a misplaced block that skips nothing is QAL-F2B.

**COD-E1 · iteration-and-shortcut-logic**

Iteration and shortcut logic: COD-E1A dedup that discards a distinct entry sharing a coarse key, COD-E1B a loop that exits before processing all valid entries. Unstable identity keys across runs are ARC-D1C; deliberate capping is COD-B2E. COD-E1C is a loop or recursion with no guaranteed progress or exit, COD-E1D logic that looks at only one element of a collection, COD-E1E per-iteration state never reset, COD-E1F a collection modified while it is iterated. E1B exits too early and E1C never exits; an AI agent loop with no cap is AGT-E1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-E1A` | dedup-logic-drops-entry-sharing-coarse-key | MEDIUM | — | — |
| `COD-E1B` | loop-exits-before-exhausting-valid-entries | LOW | — | — |
| `COD-E1C` | loop-without-progress-or-termination-bound | MEDIUM | CWE-835 | — |
| `COD-E1D` | only-one-element-of-collection-considered | MEDIUM | — | — |
| `COD-E1E` | loop-carried-state-not-reset | MEDIUM | — | — |
| `COD-E1F` | collection-mutated-during-iteration | MEDIUM | — | — |

**COD-E2 · execution-context-and-ordering**

Execution context and ordering: COD-E2A production code made unreachable by an earlier guard or exit, COD-E2B a relative path resolved against the wrong base directory. The test-code cwd form of E2B is TST-D2A. COD-E2C is a dependent step placed before its prerequisite, COD-E2D a variable read before it is assigned on some path, COD-E2E a page window applied before the filter or sort that should select its rows. Interleaving between concurrent actors is COD-F1.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-E2A` | unreachable-code-due-to-guard-placed-before-definition | CRITICAL | CWE-670 | — |
| `COD-E2B` | path-resolved-against-wrong-base-directory | MEDIUM | CWE-706 | — |
| `COD-E2C` | step-runs-before-prerequisite | MEDIUM | — | — |
| `COD-E2D` | variable-read-before-initialization | MEDIUM | CWE-457, CWE-908 | — |
| `COD-E2E` | pagination-window-applied-at-wrong-stage | MEDIUM | — | — |

**COD-E3 · branch-coverage**

Branch coverage: COD-E3A is required work behind a guard that does not govern it, COD-E3B a branch set that leaves some inputs unhandled. A lookup table missing entries is COD-C3B; a condition that is reversed or constant is COD-H2A or COD-H2B; code unreachable on every path is COD-E2A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-E3A` | guard-condition-skips-required-work | MEDIUM | — | — |
| `COD-E3B` | case-analysis-leaves-inputs-unhandled | MEDIUM | — | — |

**COD-E4 · accumulation-and-identity**

Accumulation and identity: COD-E4A is an effect applied twice for one event or without its matching reversal, COD-E4B an accumulator overwritten where it should be combined, COD-E4C a derived key that collides for distinct records. Concurrent lost updates are COD-F1C or DAT-D1C; dedup on a coarse key is COD-E1A; a user action re-entered while in flight is COD-F3E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-E4A` | effect-applied-twice-or-without-matching-reversal | MEDIUM | — | — |
| `COD-E4B` | accumulator-overwritten-instead-of-combined | MEDIUM | — | — |
| `COD-E4C` | derived-key-not-unique-across-distinct-records | MEDIUM | — | — |

### COD-F · concurrency-and-asynchrony

Concurrency and asynchrony: unsynchronised shared state and races (F1), deadlock and blocking of a loop or UI thread (F2), and misuse of async primitives, caches, and signals (F3). A race in a database transaction is DAT-D1C, on a flat file DAT-F1C; partial multi-statement writes are DAT-D1B.

**COD-F1 · shared-state**

Shared state: COD-F1A a compound operation that is not atomic, COD-F1B check-then-act (TOCTOU), COD-F1C shared mutable state with no synchronisation. F1B is a stale check, F1A a non-atomic sequence of writes, F1C an unprotected shared variable; a repeated user action is COD-F3E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-F1A` | atomicity-violation-compound-operation | MEDIUM | CWE-362 | — |
| `COD-F1B` | check-then-act-race | MEDIUM | CWE-367 | — |
| `COD-F1C` | shared-mutable-state-without-synchronization | MEDIUM | CWE-362 | — |

**COD-F2 · liveness-and-blocking**

Liveness and blocking: COD-F2A deadlock from lock ordering, COD-F2B a blocking call on an async loop or UI thread, COD-F2C an unbounded collection rendered in one pass, COD-F2D a producer blocked on a bounded channel or undrained pipe. A missing outbound timeout is OPS-A1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-F2A` | deadlock-lock-ordering | HIGH | CWE-833 | — |
| `COD-F2B` | blocking-call-in-async-context | MEDIUM | — | — |
| `COD-F2C` | unbounded-collection-rendered-in-one-pass | MEDIUM | CWE-400 | — |
| `COD-F2D` | blocked-send-or-undrained-pipe-stall | MEDIUM | — | — |

**COD-F3 · async-correctness**

Async correctness: COD-F3A a stale cache read, COD-F3B unsafe lazy initialization, COD-F3C an unawaited async result, COD-F3D an unsafe signal handler, COD-F3E a user action re-entered while in flight, COD-F3F a pending promise, request or job that is never settled (the callee-side mirror of F3C). F3B is a special case of COD-F1C, F3E is easy to confuse with COD-F1B, and an enforcement gate trusting a stale cached value is ARC-F1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-F3A` | stale-cache-read-without-invalidation | MEDIUM | — | — |
| `COD-F3B` | thread-unsafe-lazy-initialization | MEDIUM | CWE-543 | — |
| `COD-F3C` | unawaited-async-result | MEDIUM | — | — |
| `COD-F3D` | unsafe-signal-handler | MEDIUM | CWE-479 | — |
| `COD-F3E` | async-action-without-in-flight-guard | MEDIUM | — | — |
| `COD-F3F` | pending-request-never-settled | MEDIUM | — | — |

### COD-G · data-representation-and-time

Data representation: time (G1), numbers (G2), and text encoding and units (G3). User-facing text length and locale formatting is LNG (LNG-E1A, LNG-B1A); a database column whose type cannot hold the value is DAT-A1A.

**COD-G1 · temporal**

Time: COD-G1A DST-unsafe arithmetic, COD-G1B epoch milliseconds vs seconds, COD-G1C naive mixed with aware datetimes, COD-G1D wall clock used for elapsed time, COD-G1E a date-range bound at the wrong granularity (a date against a timestamp, midnight against now). G1B is the time-specific form of COD-G3C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-G1A` | dst-unsafe-time-arithmetic | MEDIUM | — | — |
| `COD-G1B` | epoch-unit-confusion-ms-vs-s | MEDIUM | — | — |
| `COD-G1C` | naive-aware-datetime-mixing | MEDIUM | — | — |
| `COD-G1D` | wall-clock-used-for-elapsed-time | LOW | — | — |
| `COD-G1E` | date-range-bound-at-wrong-granularity | MEDIUM | — | — |

**COD-G2 · numeric**

Numeric: COD-G2A money held in float, COD-G2B integer overflow or truncation, COD-G2C precision lost in a numeric conversion, COD-G2D floats compared for equality, COD-G2E an unguarded division by zero. G2A wins over G2C when the value is monetary.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-G2A` | monetary-value-in-float | HIGH | CWE-681 | — |
| `COD-G2B` | integer-overflow-or-truncation | MEDIUM | CWE-190 | — |
| `COD-G2C` | precision-loss-in-numeric-conversion | MEDIUM | CWE-681 | — |
| `COD-G2D` | float-equality-comparison | LOW | — | — |
| `COD-G2E` | unguarded-division-by-zero | MEDIUM | CWE-369 | — |

**COD-G3 · encoding-and-units**

Encoding and units: COD-G3A bytes and str conflated, COD-G3B a platform default encoding assumed, COD-G3C a quantity in the wrong unit, COD-G3D strings compared without Unicode normalization. G3D overlaps COD-C2D; user-facing byte-vs-character length is LNG-E1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-G3A` | bytes-string-conflation | MEDIUM | — | — |
| `COD-G3B` | default-encoding-assumption | MEDIUM | CWE-176 | — |
| `COD-G3C` | unit-confusion-in-quantity | MEDIUM | — | — |
| `COD-G3D` | unicode-normalization-mismatch | LOW | CWE-176 | — |

### COD-H · expression-and-operand-logic

Expression and operand logic: a single expression that type-checks and runs but computes the wrong thing. H1 is the wrong operand: a sibling variable, argument or field used in place of the intended one, or a computed result dropped so the original is used. H2 is the wrong condition or operator: a reversed sense, a condition that can only take one value, or precedence that changes the result. Readability with a correct result is QAL (QAL-A2B); the test-code forms are TST-B2D and TST-B2A; a reference that resolves to nothing is COD-C4B or COD-D3D.

**COD-H1 · operand-selection**

Operand selection: COD-H1A is a valid but wrong variable, field, argument, callee or literal used where a sibling was intended, COD-H1B a transformed value computed and dropped so the original is used. An argument of the wrong type or count is COD-D3E; an index from another sequence is COD-A2D; a misread library return is COD-D3F.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-H1A` | wrong-operand-or-argument-used | MEDIUM | — | — |
| `COD-H1B` | computed-result-discarded-original-used | MEDIUM | — | — |

**COD-H2 · condition-and-operator-logic**

Condition and operator logic: COD-H2A is a reversed condition, comparison, sign or logical operator, COD-H2B a condition that has one value for every input, COD-H2C precedence or grouping that changes the result. H2A has the opposite sense, H2B no choice at all, H2C the wrong grouping; correct but confusing precedence is QAL-A2B, and a falsy value read as absent is COD-C5B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `COD-H2A` | inverted-condition-or-operator | MEDIUM | — | — |
| `COD-H2B` | constant-or-contradictory-condition | MEDIUM | CWE-570, CWE-571 | — |
| `COD-H2C` | operator-precedence-changes-result | MEDIUM | CWE-783 | — |

## DAT — data-and-persistence

DAT covers persisted data: schema shape, migrations, query cost, transaction boundaries and DB/KV concurrency, consistency over time (schema drift, deletes, mirrors), and durable files and embedded local stores. Choose DAT when the defect sits in the persistence layer; choose COD when the same hazard is in in-memory logic (process-state races COD-F, numeric and encoding representation COD-G), OPS when it is an endpoint or service capacity limit or a startup side effect (OPS-D1B, OPS-D1A, OPS-C1B), SEC when an attacker triggers it or the data is personal data under privacy rules (SEC-B4C), and ARC when two specifications other than the live schema and its migrations disagree. Look in A for schema shape, B for migrations, C for query cost, D for transactions, E for consistency over time, and F for files and embedded stores.

### DAT-A · schema-design

Schema-design: the declared shape of stored data and whether it enforces the domain's rules. Covers column types, constraints, foreign keys and NULL semantics; see category 1.

**DAT-A1 · integrity-and-modeling**

Integrity-and-modeling: a type that cannot hold the value set is DAT-A1A; an invariant the type can hold but no CHECK/UNIQUE/NOT NULL constraint enforces is DAT-A1B; a parent reference with no FK is DAT-A1C; a NULL with no single meaning is DAT-A1D. The easy confusions are A1A/A1B (range invariants), A1B/A1C (membership via FK), A1B/A1D (a required field left nullable) and A1B/DAT-E1C (a unique constraint wrong under soft delete).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `DAT-A1A` | inappropriate-type-for-domain | MEDIUM | — | — |
| `DAT-A1B` | missing-constraint-for-invariant | MEDIUM | — | — |
| `DAT-A1C` | missing-foreign-key-relationship | MEDIUM | — | — |
| `DAT-A1D` | nullable-column-ambiguous-semantics | LOW | — | — |

### DAT-B · migrations

Migrations: what applying, re-running, reversing or silently skipping a schema migration does to production data and schema. Everything here is migration-scoped: a non-migration rewrite of stored data is DAT-F1A, and startup code that runs a migration unconditionally on every boot is OPS-C1B. See category 1.

**DAT-B1 · safety-and-reversibility**

Safety-and-reversibility: apply-time data loss is DAT-B1A (it outranks B1C irreversibility and B1D re-run safety); heavy locks during apply are DAT-B1B; no faithful down path is DAT-B1C; an unsafe re-run is DAT-B1D; a migration that applies nothing is DAT-B1E; a first-run failure swallowed and recorded as applied is DAT-B1F. The usual confusions are B1A/B1C, B1D/B1F, B1E/B1F and B1B/DAT-D1D (migration vs runtime locus).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `DAT-B1A` | destructive-migration-without-backfill | HIGH | — | — |
| `DAT-B1B` | table-lock-heavy-migration | HIGH | — | — |
| `DAT-B1C` | irreversible-migration-no-rollback | MEDIUM | — | — |
| `DAT-B1D` | non-idempotent-migration | MEDIUM | — | — |
| `DAT-B1E` | no-op-or-disabled-migration | MEDIUM | — | — |
| `DAT-B1F` | migration-error-swallowed-marked-applied | HIGH | — | — |

### DAT-C · query-patterns

Query-patterns: the cost and shape of reads and writes issued against a store. Covers missing indexes, per-row query loops, unbounded result sets and over-fetched columns; see category 1. An API endpoint lacking pagination is OPS-D1B; in-memory growth after the read is QAL-G2A.

**DAT-C1 · efficiency-and-scale**

Efficiency-and-scale: no index for a hot read is DAT-C1A; a query per row in a loop is DAT-C1B; no LIMIT on a growing set is DAT-C1C; too many columns fetched is DAT-C1D. C1C/C1D co-occur (rows vs columns), and C1C overlaps OPS-D1B and QAL-G2A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `DAT-C1A` | missing-index-for-hot-query | MEDIUM | — | — |
| `DAT-C1B` | n-plus-one-query | MEDIUM | — | — |
| `DAT-C1C` | unbounded-result-set | MEDIUM | CWE-770 | — |
| `DAT-C1D` | select-star-in-production-path | LOW | — | — |

### DAT-D · transactions-and-concurrency

Transactions-and-concurrency: whether multi-statement database or KV work is atomic, isolated and short. Covers isolation choice, missing transaction boundaries, read-modify-write races and long-held transactions; see category 1. The flat-file analogue is area F; in-memory races are COD-F.

**DAT-D1 · isolation-and-atomicity**

Isolation-and-atomicity: a transaction whose isolation level is too weak for its invariant is DAT-D1A; no transaction around writes that must be all-or-nothing is DAT-D1B; concurrent writers racing on a read-modify-write with no lock or CAS is DAT-D1C; a transaction held open across expensive work is DAT-D1D. The easy confusions are D1A/D1C, D1B/DAT-E1B, and D1D/DAT-B1B (runtime vs migration). For a check-then-insert race with no unique constraint, cite DAT-A1B when the fix is the constraint and D1C when the finding is the race window.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `DAT-D1A` | isolation-level-mismatch | HIGH | — | — |
| `DAT-D1B` | missing-transaction-boundary | HIGH | — | — |
| `DAT-D1C` | read-modify-write-race | HIGH | CWE-362 | — |
| `DAT-D1D` | long-running-transaction | MEDIUM | — | — |

### DAT-E · data-lifecycle

Data-lifecycle: stored data that becomes inconsistent over time, through ORM-vs-DDL drift, deletes, soft-delete semantics, or mirrors that diverge from their source; see category 1. Retention of personal data is SEC-B4C, and audit records destroyed by a delete cascade are SEC-C4C, not here.

**DAT-E1 · retention-and-drift**

Retention-and-drift: ORM model vs migration DDL drift is DAT-E1A; a delete path that strands rows is DAT-E1B; soft delete applied inconsistently is DAT-E1C; a mirror or derived store that durably contradicts its source is DAT-E1D. The easy confusions are E1A/DAT-B1E (a disabled migration causing drift), E1B/DAT-A1C (orphans), E1B/DAT-D1B (mid-sequence failure) and E1C/DAT-A1B (unique constraints).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `DAT-E1A` | code-schema-drift-without-migration | HIGH | — | — |
| `DAT-E1B` | orphaned-rows-on-delete | MEDIUM | — | — |
| `DAT-E1C` | soft-delete-inconsistency | MEDIUM | — | — |
| `DAT-E1D` | mirror-source-divergence | MEDIUM | — | — |

### DAT-F · durable-file-and-local-state

Durable-file-and-local-state: persistence to flat files and embedded stores (config, caches, state files, BoltDB, on-disk JSON). Category 1 is how such files are written; category 2 is their format and how they are read back. Durable state written to an ephemeral scratch location is ARC-E2A; a schema migration's data loss is DAT-B1A, not F.

**DAT-F1 · write-durability-and-atomicity**

Write-durability-and-atomicity: an overwrite with no backup is DAT-F1A; truncate-in-place with no temp+rename is DAT-F1B; a concurrent read-modify-write with no file lock is DAT-F1C. F1B prevents torn files, not lost updates (F1C). The DB analogue of F1C is DAT-D1C, and the migration analogue of F1A is DAT-B1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `DAT-F1A` | destructive-rewrite-without-backup | HIGH | — | — |
| `DAT-F1B` | non-atomic-file-write | MEDIUM | — | — |
| `DAT-F1C` | lost-update-on-unsynchronized-file | MEDIUM | — | — |

**DAT-F2 · format-and-read-safety**

Format-and-read-safety: no version marker in a persisted format is DAT-F2A; reading a persisted file into memory with no size bound is DAT-F2B. An unversioned data contract exchanged between pipeline phases or components is ARC-D1F; a network response read unbounded is SEC-F2A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `DAT-F2A` | unversioned-persisted-format | MEDIUM | — | — |
| `DAT-F2B` | unbounded-persisted-file-read | LOW | CWE-789 | — |

## LNG — language-and-internationalization

LNG (language and internationalization) covers defects that make user-facing text untranslatable, ungrammatical, wrongly formatted or wrongly rendered for users in a locale, language or script other than the source one. Choose LNG over ACC when the problem is translation, locale formatting or text direction rather than what assistive technology can announce (an untranslated aria-label is LNG-A1A, a missing accessible name is ACC-A1A). Choose COD area G (temporal, encoding-and-units) or DAT (column types and persisted formats) when encoding, normalization or time handling produces a wrong result in program logic or stored data rather than in displayed text, and QAL for inert hygiene in strings (typos, style-only concatenation, orphaned assets). Look in A for strings that never reach the i18n layer, B for numbers, dates and plurals, C for sentence composition, D for catalog keys and translated values that break their source's placeholders or markup, E for character-level measurement and truncation, F for right-to-left layout.

### LNG-A · externalization

Externalization: user-facing text that does not go through the i18n layer at all, so it cannot be translated. Category 1 separates a whole hardcoded literal (LNG-A1A) from a message assembled in code (LNG-A1B).

**LNG-A1 · string-externalization**

A complete user-facing literal written at point-of-use is LNG-A1A; a message built by concatenating or interpolating in code outside the catalog is LNG-A1B. Easy to confuse: when the pieces ARE translated but glued together, that is LNG-C1A, and a key that exists in code but not in the catalog is LNG-D1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `LNG-A1A` | hardcoded-user-facing-string | MEDIUM | — | — |
| `LNG-A1B` | string-assembled-outside-i18n | LOW | — | — |

### LNG-B · locale-formatting

Locale formatting: values whose rendering depends on locale conventions (number separators, date order, currency, plural forms). Category 1 holds number/date/currency formatting (LNG-B1A) and plural rules (LNG-B1B).

**LNG-B1 · locale-aware-formatting**

Hardcoded separators, date patterns or currency placement are LNG-B1A; an n==1-else-'s' plural rule is LNG-B1B. Easy to confuse: a naive/aware datetime mix is COD-G1C and a wrong unit or currency conversion is COD-G3C; a time shown in the right zone but the wrong pattern is still LNG-B1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `LNG-B1A` | locale-unaware-number-date-format | LOW | — | — |
| `LNG-B1B` | naive-pluralization | LOW | — | — |

### LNG-C · grammar

Grammar: messages whose translated parts are composed in code so word order, gender or agreement breaks in other languages. Category 1 holds the concatenated-translation code (LNG-C1A).

**LNG-C1 · translation-composition**

Separately translated fragments glued or interpolated into a sentence are LNG-C1A. Easy to confuse: untranslated pieces assembled in code are LNG-A1B, and a count-based plural branch is LNG-B1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `LNG-C1A` | translation-assembled-by-concatenation | MEDIUM | — | — |

### LNG-D · key-drift

Key drift: the translation catalog and the keys code references fall out of sync. Category 1 holds the key-lifecycle code (LNG-D1A). Category 2 holds translated values that break the structure of their source (LNG-D2A).

**LNG-D1 · key-management**

A referenced key missing with no fallback, or a renamed or unused key left behind, is LNG-D1A. Easy to confuse: a string that was never given a key is LNG-A1A. A key that exists but whose translated value breaks its placeholders or markup is LNG-D2A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `LNG-D1A` | translation-key-drift-or-missing-fallback | LOW | — | — |

**LNG-D2 · catalog-value-integrity**

A translated value whose placeholders, markup, escapes or ICU or plural syntax differ from its source is LNG-D2A. Easy to confuse: a key missing from the catalog is LNG-D1A, and a syntax error in an embedded fragment outside the catalog is COD-C4A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `LNG-D2A` | translation-value-breaks-source-structure | LOW | — | — |

### LNG-E · encoding

Encoding: user-facing text measured, truncated or indexed at the wrong unit (bytes or UTF-16 code units instead of characters or graphemes). Category 1 holds LNG-E1A; encoding defects in program logic belong to COD area G, and a stored column sized in bytes rather than characters is DAT-A1A.

**LNG-E1 · text-encoding**

Text limited, truncated or split mid-character for display is LNG-E1A. Easy to confuse: bytes and str mixed in logic is COD-G3A, decoding with an implicit default encoding is COD-G3B, NFC/NFD mismatch in comparison or lookup is COD-G3D, and a silent truncation of a result set is COD-B2E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `LNG-E1A` | byte-vs-codepoint-length-confusion | LOW | CWE-176 | — |

### LNG-F · directionality

Directionality: UI that assumes left-to-right text and layout, including user-supplied mixed-direction text that is not isolated. Category 1 holds the RTL/bidi code (LNG-F1A).

**LNG-F1 · directionality**

Hardcoded left/right, a missing dir attribute, physical instead of logical CSS properties, or un-isolated user-supplied mixed-direction text is LNG-F1A. Easy to confuse: a missing document or element language attribute is not F1A, and bidi control characters used to disguise code or identifiers are a spoofing hazard, not a layout defect.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `LNG-F1A` | missing-rtl-bidi-support | LOW | — | — |

## OPS — production-readiness

OPS (production-readiness) covers how running code behaves as a deployed service under real operating conditions: hung or failing dependencies, start/stop lifecycle, boot-time configuration, capacity limits, and whether failures are visible to operators at all. Choose OPS when the failure is internal or systemic (self-inflicted load, a slow dependency, a restart). Route an attacker-sized request or response to SEC, a swallow that leaves the program on a wrong or missing result to COD, a migration or query-shape defect to DAT, a deliberate architectural fail-open decision to ARC, poor-quality diagnostics (a log that exists but is vague) to QAL area I, and agent loop or tool budgets to AGT. Look in A (resilience) for outbound calls and retries, B (lifecycle) for shutdown and health checks, C (deployment-config) for boot-time config and side effects, D (resource-limits) for unbounded growth, and E (observability) for failures that leave no signal.

### OPS-A · resilience

Resilience of outbound calls to backing services (network, IPC, subprocess): whether a call is bounded in time and whether failures are retried safely. Category 1 holds the timeout code and the retry-amplification code.

**OPS-A1 · external-call-resilience**

A call with no bounded timeout is OPS-A1A; a retry with no backoff or jitter is OPS-A1B. Easy to confuse: a test that shells out with no timeout is TST-G3B, an unbounded response body read is SEC-F2A, and a blocking call on an async path is COD-F2B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `OPS-A1A` | missing-timeout-on-external-call | HIGH | — | — |
| `OPS-A1B` | retry-without-backoff-or-jitter | MEDIUM | — | — |

### OPS-B · lifecycle

Process lifecycle as an orchestrator sees it: how a service stops and how it reports health. Category 1 points at the shutdown-drain and health-check codes.

**OPS-B1 · startup-and-shutdown**

Dropping in-flight work on SIGTERM/stop is OPS-B1A, including a stop sequence that never flips readiness before draining. A health or readiness endpoint that reports healthy without checking anything real (a static 200, or liveness standing in for readiness) is OPS-B1B. A signal handler that does unsafe work is COD-F3D, and a torn file left by a kill mid-write is DAT-F1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `OPS-B1A` | no-graceful-shutdown-drain | HIGH | — | — |
| `OPS-B1B` | fake-or-noop-health-check | MEDIUM | — | — |

### OPS-C · deployment-config

What happens at boot: whether configuration is validated before serving and whether startup performs unguarded side effects. Category 1 points at the config-validation and startup-side-effect codes.

**OPS-C1 · startup-configuration**

Config consumed at boot without validation, failing late, is OPS-C1A; an unconditional side effect on every boot is OPS-C1B. A loader that picks a permissive default on missing or corrupt config is COD-B1A; a migration that is not safe to re-run is DAT-B1D, and one whose failure is swallowed and recorded as applied is DAT-B1F.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `OPS-C1A` | unvalidated-startup-configuration | MEDIUM | — | — |
| `OPS-C1B` | unconditional-startup-side-effect | LOW | — | — |

### OPS-D · resource-limits

Capacity bounds under load: memory, connections, threads, CPU and result-set size with no cap, quota or backpressure. Category 1 points at the general unbounded-consumption code and the result-set code.

**OPS-D1 · resource-bounds**

General unbounded growth of a concurrency, capacity or in-process memory resource (connections, threads/tasks, queues, caches, CPU fan-out) is OPS-D1A; a list endpoint or query with no pagination or cap is OPS-D1B (until the OPS-D1B/DAT-C1C overlap is resolved, cite DAT-C1C when the fix is the query's LIMIT and OPS-D1B when the fix is the endpoint's page/limit contract). Easy to confuse: QAL-G2A (whole collection loaded into memory), DAT-F2B (unbounded file read), SEC-H4B / SEC-F2A (unbounded request / response size), AGT-E1A / AGT-E1B (agent loop or tool budget), and COD-A1A (a leaked file handle).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `OPS-D1A` | unbounded-resource-consumption | HIGH | — | — |
| `OPS-D1B` | missing-pagination-or-result-cap | MEDIUM | — | — |

### OPS-E · observability

Failure visibility at runtime: an error is handled or swallowed and leaves no log, metric or trace for operators. Category 1 points at the silent-failure code; diagnostic log quality and trace propagation belong to QAL area I.

**OPS-E1 · failure-visibility**

A runtime failure that is handled or ignored and emits no log, metric or trace is OPS-E1A. When the swallow makes the program proceed on wrong or missing data it is COD-B2C; a security-relevant swallow is SEC-F1B; an overbroad catch is ARC-F2G; a swallowed CI step is ARC-C2B; a migration failure swallowed and marked applied is DAT-B1F; a log that exists but is vague is QAL-I1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `OPS-E1A` | silent-failure-without-telemetry | MEDIUM | — | — |

## QAL — quality-maintainability

QAL covers code and docs that work but are harder to read, change or keep consistent: naming, formatting, inert stale references, duplication, dead code, convention drift, avoidable recomputation, complexity and diagnostic quality. Use COD when the instance gives a wrong result or breaks a contract, ARC when two sources of truth disagree or the fix needs a new structural owner, TST when the same hazard sits in test code (for example TST-C5C, TST-C5D, TST-G1A, TST-G2A), ACC for an assistive-technology defect, and OPS, DAT or SEC when the cost is runtime capacity, query volume or attacker-reachable resource use. Start with A (readability) or B (mechanical style) for local text problems, C for documentation, D and E for copies and leftovers, F for placement and convention, G for wasted work, H for complexity and I for logs and traces.

### QAL-A · readability

Readability of names, expressions and comments at a single site, where the code is correct but a reader can misread it. Names go in A1 and expressions, numbers and comments in A2. Convention mismatches across files go in F3.

**QAL-A1 · naming**

Naming problems. QAL-A1B is a mixed naming style. QAL-A1C is a name that clashes with an existing domain concept. A misleading test or helper name is TST-C3B or TST-C3C, and a cross-host field-name mismatch is QAL-F3C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-A1B` | inconsistent-naming-convention | INFO | — | opportunity |
| `QAL-A1C` | name-collision-with-domain-concept | INFO | — | — |

**QAL-A2 · clarity**

Clarity of an expression or literal. Use QAL-A2B for precedence a reader can misread, QAL-A2C for an unexplained number or a fixed index, and QAL-A2D for comments that only restate the code. A hardcoded index that is actually wrong is COD-A2B, and an out-of-range access is COD-A2C. A precedence bug that actually evaluates wrongly is COD-H2C. The same magic value in a test is TST-C5D.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-A2B` | confusing-expression-precedence | LOW | CWE-1078 | — |
| `QAL-A2C` | magic-number-or-fragile-hardcoded-index | LOW | — | opportunity |
| `QAL-A2D` | comment-noise | INFO | — | opportunity |

### QAL-B · style-and-formatting

Mechanical style: import statements, whitespace and layout, and string-building idioms. Most entries here can be caught by a linter (automated_by). Choose B only when the finding is about how a line is written. Where code is placed belongs in F2, and conventions shared across modules belong in F1 or F3.

**QAL-B1 · imports**

Import statements within one file. QAL-B1A is several imports on one line, QAL-B1B is an import placed mid-file or inside a function, and QAL-B1C is an import repeated or shadowed. Inconsistent import style across modules is QAL-F1B. The test-code forms are TST-C5C and TST-G2A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-B1A` | combined-imports-single-line | LOW | CWE-1078 | auto: ruff:E401 |
| `QAL-B1B` | mid-file-or-inline-import-placement | LOW | CWE-1078 | auto: ruff:E402 |
| `QAL-B1C` | redundant-shadowing-import | LOW | CWE-1041 | auto: ruff:F811 |

**QAL-B2 · whitespace-and-layout**

Whitespace and line layout. QAL-B2A is an overlong line, QAL-B2B is an awkward continuation, QAL-B2C is missing blank lines and QAL-B2D is inconsistent spacing inside literals. These are pure formatting, so pick whichever names the visible symptom.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-B2A` | line-too-long | LOW | CWE-1078 | auto: ruff:E501 |
| `QAL-B2B` | misaligned-or-awkward-continuation | LOW | CWE-1078 | — |
| `QAL-B2C` | missing-blank-line-separation | LOW | CWE-1078 | — |
| `QAL-B2D` | inconsistent-literal-whitespace | INFO | CWE-1078 | — |

**QAL-B3 · string-formatting**

String-building idioms. QAL-B3B is f-strings and %-formatting mixed in one file, and QAL-B3C is + concatenation where the file otherwise uses f-strings. QAL-B3A covers the prefix convention of diagnostic messages, not the formatting idiom. A message lacking identifying context is QAL-I1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-B3A` | inconsistent-diagnostic-prefix-convention | LOW | CWE-1078 | — |
| `QAL-B3B` | mixed-fstring-percent-formatting | LOW | CWE-1078 | — |
| `QAL-B3C` | string-concatenation-instead-of-fstring | LOW | CWE-1078 | — |

### QAL-C · documentation

Documentation hygiene: references that have gone stale, and doc text that lags the code without breaking anything. Under the routing principle, inert staleness homes here. Stale pointers are C1 and inert doc-text drift is C2. If a missing reference breaks the code or build, it is ARC-D3A. If a doc and the code are competing sources of truth for the same fact, it is ARC-G1B. If a documented feature does not exist at all, it is COD-D2B.

**QAL-C1 · stale-references**

Stale pointers that break nothing. QAL-C1A is a URL, QAL-C1C is a file path and QAL-C1D is a version number. A stale packaging-manifest URL is ARC-B1C, a doc describing an artifact the repo lacks is ARC-D3B, and a path filter that no longer matches what it should is ARC-C1B. QAL-C1B covers documentation lists in an inconsistent order.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-C1A` | stale-external-url-reference | MEDIUM | — | — |
| `QAL-C1B` | inconsistent-ordering-in-docs | LOW | — | — |
| `QAL-C1C` | stale-file-path-reference | LOW | CWE-1059 | — |
| `QAL-C1D` | stale-version-number | LOW | CWE-1059 | — |

**QAL-C2 · docs-code-drift**

Doc text that has drifted. QAL-C2A is a schema or example stricter than reality but inert, QAL-C2B is one document contradicting itself, QAL-C2C is CLI docs lagging real flags, QAL-C2D is a docstring error contract that is wrong, and QAL-C2F is config behavior left undocumented. Easy to confuse: QAL-C2A vs COD-D1B (live rejection), QAL-C2B vs COD-D2C (contradictory spec documents), and QAL-C2C/QAL-C2F vs COD-D2D (a capability missing from the docs entirely). QAL-C2E (typos) is text hygiene, not drift.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-C2A` | schema-or-example-stricter-than-reality | MEDIUM | — | — |
| `QAL-C2B` | self-contradictory-documentation | MEDIUM | — | — |
| `QAL-C2C` | cli-docs-out-of-sync-with-implementation | LOW | — | — |
| `QAL-C2D` | docstring-inaccurate-error-contract | LOW | — | — |
| `QAL-C2E` | typo-in-shipped-text | LOW | — | — |
| `QAL-C2F` | undocumented-configuration-behavior | LOW | — | — |

### QAL-D · duplication

Copy-paste duplication that can be consolidated within the existing structure. The finding is the copies themselves. If the fix needs a new shared module or a canonical owner, use ARC-A3A or ARC-A5A. Duplicated test helpers are TST-C2B or TST-G1B.

**QAL-D1 · duplicated-logic**

Duplicated code. QAL-D1A is an inline block of business logic, QAL-D1B is a constant or literal table and QAL-D1C is a named helper function. A dead, drifted duplicate validator is QAL-E1B. Duplication left alone on purpose because it is tangled with an open correctness finding is QAL-H2B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-D1A` | duplicated-business-logic-block | MEDIUM | CWE-1041 | opportunity |
| `QAL-D1B` | duplicated-constant-definition | MEDIUM | CWE-1041 | — |
| `QAL-D1C` | duplicated-helper-function | MEDIUM | CWE-1041 | opportunity |

### QAL-E · dead-code

Leftovers that nothing uses: dead config, retired registrations, orphaned assets and unused functions. If the code cannot run because of a misplaced guard or return, it is COD-E2A. Unused test fixtures are TST-E1B.

**QAL-E1 · dead-configuration**

Config or rule definitions that nothing reads. QAL-E1A is a setting whose consumer is off or absent. QAL-E1B is an unused, drifted duplicate of a validator, regex or constant. A setting that implies an enforcement that does not happen is ARC-F1E, and contradictory lint settings are ARC-B1E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-E1A` | dead-configuration-setting | LOW | CWE-561 | — |
| `QAL-E1B` | unused-duplicate-validator-left-in-code | LOW | CWE-561, CWE-1041 | — |

**QAL-E2 · stale-artifacts**

Artifacts a past change left behind. QAL-E2B is a retired component that is still registered (compare ARC-A4C, shadow registries without parity), and QAL-E2C is CSS or asset rules with no referencing markup.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-E2B` | retired-component-still-registered | MEDIUM | CWE-561 | — |
| `QAL-E2C` | orphaned-asset-rules | INFO | — | — |

**QAL-E3 · unused-code**

Unused code. QAL-E3A is a function with no callers. Unreachable code is COD-E2A, and an unused duplicate validator is QAL-E1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-E3A` | dead-code-unused-function | LOW | — | — |

### QAL-F · structure-and-convention

Where code lives and whether it follows the codebase's own conventions: how imports resolve across modules, code in an unusual location, and convention drift (noqa usage, field naming, type-hint adoption). Single-line import style is B1. A missing package structure that forces path hacks is ARC-A2C, and the test-suite form is TST-G1A.

**QAL-F1 · import-dependency-structure**

How imports resolve across modules. QAL-F1A is an implicit sys.path or caller-provided import dependency, and QAL-F1B is import style varying between modules. Easy to confuse: ARC-A2C (packaging-level resolution hack), TST-G1A (the test-suite form) and TST-G2A (inconsistent imports inside test methods).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-F1A` | implicit-sys-path-or-import-dependency | MEDIUM | — | — |
| `QAL-F1B` | inconsistent-import-style-across-modules | MEDIUM | CWE-1099 | — |

**QAL-F2 · code-placement**

Code placed in the wrong spot. QAL-F2A is logic embedded in a non-standard host such as CI YAML, and QAL-F2B is a cosmetic __main__ guard sitting mid-file. When the guard hides code, it is COD-E2A for production code and TST-C1A for tests. When embedded CI logic is also untested, that untested path is ARC-C1C, not a higher grade of QAL-F2A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-F2A` | logic-embedded-in-non-standard-location | LOW | — | — |
| `QAL-F2B` | main-guard-or-block-misplaced-mid-file | LOW | CWE-1078 | — |

**QAL-F3 · convention-divergence**

Divergence from the codebase's own convention. QAL-F3B is noqa usage, QAL-F3C is per-host field names and QAL-F3D is partial type-hint adoption. A naming-style mix inside one module is QAL-A1B. A cross-host parity gap in content (rather than naming) is ARC-E3C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-F3B` | inconsistent-noqa-annotation-usage | LOW | — | auto: ruff:RUF100 |
| `QAL-F3C` | inconsistent-per-host-field-naming | INFO | CWE-1099 | — |
| `QAL-F3D` | partial-type-hint-adoption | INFO | — | opportunity |

### QAL-G · efficiency

Avoidable work and memory use in-process: recomputation, missing caches and whole-collection loads. Repeated database queries are DAT-C1B, unbounded query results are DAT-C1C, attacker-reachable resource use is SEC-H4B or SEC-F2A, and capacity under load is OPS-D1A.

**QAL-G1 · redundant-computation**

Work repeated for no reason. QAL-G1A is loop-invariant work not hoisted, QAL-G1B is a pure or idempotent load repeated across calls, and QAL-G1C is the narrow case of repeated filesystem stat or realpath calls on an unchanging path. Pick QAL-G1C only for filesystem-metadata calls and QAL-G1A for other per-iteration work. A query issued per row is DAT-C1B, and a stale cache after memoizing is COD-F3A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-G1A` | loop-invariant-not-hoisted | LOW | — | opportunity |
| `QAL-G1B` | missing-memoization | LOW | — | opportunity |
| `QAL-G1C` | repeated-filesystem-stat | LOW | — | opportunity |

**QAL-G2 · memory-and-scale**

Memory growing with the data. QAL-G2A is an in-memory collection loaded whole. The neighbours are DAT-C1C (DB result set), DAT-F2B (persisted file read), COD-F2C (UI rendering) and OPS-D1B (API response cap).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-G2A` | unbounded-collection-load | MEDIUM | CWE-400 | — |

### QAL-H · complexity-and-simplification

Complexity, and how judgment is applied when simplifying. H1 covers code that is too complex, and H2 covers simplification that goes wrong or abstraction that adds nothing. A function mixing separable concerns is the structural ARC-A1C.

**QAL-H1 · complexity**

Local complexity. QAL-H1A is a whole function that is too long or has too many branches. QAL-H1B is a single construct nested too deeply (nested ternaries, arrow code). Pick H1B when one construct is the problem and H1A when the function as a whole is.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-H1A` | overly-complex-function | MEDIUM | — | opportunity |
| `QAL-H1B` | excess-nesting-complexity | LOW | — | opportunity |

**QAL-H2 · simplification-judgment**

Simplification judgment. QAL-H2A is a simplification that made code worse, and QAL-H2C is an abstraction that adds no value. QAL-H2B applies only when near-duplicate code was explicitly deferred from unification because of an open correctness finding. Without a recorded deferral, cite QAL-D1A or QAL-D1C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-H2A` | harmful-oversimplification | MEDIUM | — | — |
| `QAL-H2B` | correctness-entangled-duplication-deferred | LOW | — | opportunity |
| `QAL-H2C` | needless-abstraction | LOW | — | opportunity |

### QAL-I · observability

Diagnostics quality: logs and traces that exist but help too little. An error swallowed with no telemetry at all is OPS-E1A, sensitive data in logs is SEC-B4A or SEC-B2B, and a missing audit record is SEC-C4B.

**QAL-I1 · diagnostics**

Diagnostic content. QAL-I1A is trace context dropped across a call, and QAL-I1B is a log message with no identifying context. An error message that names the wrong cause is COD-B2B, and a mixed message-prefix convention is QAL-B3A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `QAL-I1A` | missing-trace-context-propagation | LOW | — | — |
| `QAL-I1B` | vague-log-message-without-context | INFO | CWE-778 | — |

## SEC — security

SEC covers defects an adversary or untrusted input can exploit, or that weaken a security boundary or the security tooling that guards it. Choose SEC when the harm needs an attacker or untrusted input. With no adversary, a wrong result is COD and an internal or systemic capacity or timeout failure is OPS (SCHEMA OPS/SEC rule). A security control that degrades to permit on missing or malformed config is ARC-F2E, agent tool grants and prompt injection are AGT, and a generic missing test is TST. Start from the area that matches the sink: A injection, B output and data exposure, C identity/access/crypto/audit, D path and URL resolution, E supply chain, F adversarial-input robustness, G security tooling and scan integrity, H web session and request boundaries.

### SEC-A · injection-and-unsafe-execution

Untrusted data reaching an interpreter: shell/process (A1), language eval and deserialization (A2), SQL (A3), XML entity processing (A4), and other query and filter languages such as LDAP, NoSQL or GraphQL (A5). Where a category pairs a demonstrated-dataflow code with a heuristic sibling, cite the demonstrated code only when untrusted input is shown reaching the sink.

**SEC-A1 · command-execution**

SEC-A1A when untrusted input is shown to reach a shell or argv sink. SEC-A1B for a pattern-only subprocess flag with no dataflow. Bare-name PATH lookup on an attacker-writable path is SEC-D1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-A1A` | os-command-injection | HIGH | CWE-78, CWE-88 | — |
| `SEC-A1B` | unsafe-subprocess-invocation-pattern | LOW | CWE-78, CWE-88 | — |

**SEC-A2 · code-injection-and-deserialization**

SEC-A2A for eval/exec of untrusted strings, SEC-A2B for deserializers that instantiate types (pickle, unsafe YAML). Build files that execute by design are SEC-E3A, not A2.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-A2A` | eval-of-untrusted-input | CRITICAL | CWE-95, CWE-94 | — |
| `SEC-A2B` | insecure-deserialization-of-untrusted-data | HIGH | CWE-502 | — |

**SEC-A3 · sql-injection**

SEC-A3A for untrusted input concatenated into SQL text instead of bound as a parameter. A slow query is DAT-C1 (for example DAT-C1B, N+1); an unbounded result set is OPS-D1B. Other query and filter languages are SEC-A5A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-A3A` | sql-injection-via-string-concatenation | CRITICAL | CWE-89 | — |

**SEC-A4 · xml-and-entity-processing**

SEC-A4A when untrusted XML is parsed with entities or DTDs enabled. SEC-A4B for an XML-library rule hit with no dataflow or configuration evidence.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-A4A` | xxe-vulnerable-xml-parsing | MEDIUM | CWE-611, CWE-776 | — |
| `SEC-A4B` | xml-library-import-flagged | LOW | CWE-611 | — |

**SEC-A5 · non-sql-query-injection**

SEC-A5A for untrusted input interpolated into a non-SQL query or filter language (LDAP, SCIM, SPARQL, GraphQL, JMESPath, full-text MATCH, NoSQL operator objects) without that language's own escaping. SQL is SEC-A3A; a wrongly built regex is COD-C2E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-A5A` | non-sql-query-language-injection | HIGH | CWE-90, CWE-943 | — |

### SEC-B · output-handling-and-data-exposure

Content leaving the system unsafely: injection into generated output (B1), disclosure through debug, errors and logs (B2), secrets at rest, in the environment, in process arguments or sent to the wrong host (B3), personal-data handling (B4). Choose by what leaks: markup or script (B1), runtime detail or credentials (B2), stored credentials (B3), personal data (B4).

**SEC-B1 · output-encoding-and-report-hardening**

SEC-B1C is the general code for unescaped untrusted content in a generated artifact. SEC-B1A is the auto-posted markdown/@-mention variant and SEC-B1B the unsafe link-scheme variant. SEC-B1D (remote loads) and SEC-B1E (no CSP) are report hardening, not injection.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-B1A` | markdown-mention-injection-in-automated-comments | MEDIUM | CWE-74 | — |
| `SEC-B1B` | unsafe-url-scheme-allowed-in-links | MEDIUM | CWE-79, CWE-601 | — |
| `SEC-B1C` | untrusted-content-unsanitized-in-generated-output | MEDIUM | CWE-79, CWE-116 | — |
| `SEC-B1D` | unintended-external-resource-load-in-offline-report | LOW | CWE-200 | — |
| `SEC-B1E` | missing-content-security-policy-in-generated-report | INFO | CWE-1021, CWE-693 | — |

**SEC-B2 · information-disclosure**

SEC-B2A is secrets through a debug endpoint, SEC-B2B credentials written to output or logs, SEC-B2C a redactor that exists but misses cases, SEC-B2D verbose errors with no secret in them. B2B and B2C differ on whether a redaction control exists.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-B2A` | debug-endpoint-secret-exposure | HIGH | CWE-215, CWE-200 | — |
| `SEC-B2B` | credentials-printed-to-output-or-logs | MEDIUM | CWE-532 | — |
| `SEC-B2C` | incomplete-sensitive-data-redaction | MEDIUM | CWE-200 | — |
| `SEC-B2D` | verbose-error-message-disclosure | LOW | CWE-209 | — |

**SEC-B3 · secrets-handling**

SEC-B3A only for a confirmed, real credential. Detector hits of unconfirmed validity are SEC-B3C. SEC-B3B is secrets exposed through a subprocess inheriting the full environment. SEC-B3D is a live credential stored in plaintext in a database or data file, SEC-B3E a credential attached to a request whose destination is not validated, SEC-B3F a secret passed as a command-line argument. B3A and B3C are secrets in the repository; B3D is secrets the running application stores.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-B3A` | embedded-credential-or-api-key-in-repo | HIGH | CWE-798 | — |
| `SEC-B3B` | full-environment-inherited-by-subprocess | MEDIUM | CWE-200 | — |
| `SEC-B3C` | hardcoded-secret-heuristic-flag | LOW | CWE-259, CWE-798 | — |
| `SEC-B3D` | credential-stored-unencrypted-at-rest | MEDIUM | CWE-312, CWE-256 | — |
| `SEC-B3E` | credential-forwarded-to-unvalidated-destination | MEDIUM | CWE-522, CWE-200 | — |
| `SEC-B3F` | secret-exposed-in-process-arguments | MEDIUM | CWE-214 | — |

**SEC-B4 · privacy-and-data-protection**

SEC-B4A is personal data in logs. SEC-B4B (over-collection), SEC-B4C (retention) and SEC-B4D (subject-rights path) are distinct lifecycle defects; split a finding that cites more than one.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-B4A` | pii-in-logs | MEDIUM | CWE-532 | — |
| `SEC-B4B` | excessive-data-collection | LOW | CWE-359 | — |
| `SEC-B4C` | missing-retention-limit | LOW | — | — |
| `SEC-B4D` | missing-data-subject-rights-path | LOW | — | — |

### SEC-C · identity-access-and-cryptography

Who may do what, and with what proof: access control (C1), authentication (C2), cryptographic primitives (C3), security audit logging (C4). Agent tool-grant scope routes to AGT-B1; inconsistent gates across sibling scripts route to ARC-F1C.

**SEC-C1 · access-control**

SEC-C1C is a missing role/function check and SEC-C1F a missing per-object ownership check; split a finding that cites both. SEC-C1B is a hidden backdoor trigger. SEC-C1D is a mutation through ambient credentials or context in one script; when the finding is that sibling scripts gate inconsistently, cite ARC-F1C. SEC-C1A is excess container privilege; SEC-C1E is root with no other excess. SEC-C1G is a secrets or trusted file created with a broad file mode.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-C1A` | excessive-container-network-and-filesystem-privilege | HIGH | CWE-250, CWE-1008 | — |
| `SEC-C1B` | hardcoded-backdoor-trigger | HIGH | CWE-506, CWE-489 | — |
| `SEC-C1C` | missing-function-level-authorization | HIGH | CWE-862, CWE-285 | — |
| `SEC-C1D` | ambient-authority-unscoped-mutation | MEDIUM | CWE-284 | — |
| `SEC-C1E` | container-runs-as-root | LOW | CWE-250 | — |
| `SEC-C1F` | missing-object-level-authorization | HIGH | CWE-639, CWE-566 | — |
| `SEC-C1G` | sensitive-file-created-with-permissive-mode | MEDIUM | CWE-276, CWE-732 | — |

**SEC-C2 · authentication**

SEC-C2A is no throttling, SEC-C2B a non-constant-time compare, SEC-C2C a response-discrepancy oracle. All three often show up on one login endpoint; split them, do not merge. SEC-C2D is a single-use proof (a reset token, TOTP step or assertion) accepted again; SEC-C2E is shipped deployment config that exposes a service with no authentication.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-C2A` | missing-brute-force-protection | MEDIUM | CWE-307 | — |
| `SEC-C2B` | timing-unsafe-credential-comparison | MEDIUM | CWE-208 | — |
| `SEC-C2C` | user-enumeration-via-response-discrepancy | MEDIUM | CWE-203, CWE-204, CWE-205 | — |
| `SEC-C2D` | single-use-auth-proof-replayable | MEDIUM | CWE-294, CWE-640 | — |
| `SEC-C2E` | service-exposed-without-auth-in-deployment-config | MEDIUM | CWE-306, CWE-1188 | — |

**SEC-C3 · cryptography**

SEC-C3A is a weak PRNG for a security value, SEC-C3B a broken standard algorithm or mode, SEC-C3C a non-cryptographic checksum used in a security role. SEC-C3D is disabled TLS or SSH peer verification, SEC-C3E a credential sent over a cleartext or downgradable transport: C3D has TLS without verification, C3E has no TLS.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-C3A` | weak-prng-for-security-token | HIGH | CWE-338 | — |
| `SEC-C3B` | weak-standard-crypto-algorithm | HIGH | CWE-327 | — |
| `SEC-C3C` | non-cryptographic-hash-in-security-context | MEDIUM | CWE-328, CWE-327 | — |
| `SEC-C3D` | tls-or-host-key-verification-disabled | MEDIUM | CWE-295, CWE-297 | — |
| `SEC-C3E` | credential-sent-over-cleartext-transport | MEDIUM | CWE-319, CWE-523 | — |

**SEC-C4 · logging-and-monitoring**

SEC-C4B when no audit record is written. SEC-C4C when the record is written but destroyed through the channel it audits.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-C4B` | missing-audit-logging-for-sensitive-action | LOW | CWE-778, CWE-223 | — |
| `SEC-C4C` | audit-trail-not-durable-destroyed-by-deletion | MEDIUM | — | — |

### SEC-D · untrusted-path-and-resource-resolution

Attacker-influenced names resolved to resources: filesystem and search paths (D1) and server-side URL fetches (D2). Resolving against the wrong base directory with no attacker is COD-E2B.

**SEC-D1 · path-and-search-resolution**

SEC-D1A is a ../ or absolute path escape, SEC-D1C symlink following during copy or extract, SEC-D1B an attacker-writable search path for binaries, modules or plugins. SEC-D1D is a write to a predictable path in a shared directory with no exclusive creation.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-D1A` | path-traversal-via-unvalidated-input | HIGH | CWE-22 | — |
| `SEC-D1B` | uncontrolled-search-path-element | HIGH | CWE-426, CWE-427 | — |
| `SEC-D1C` | unsafe-symlink-following-on-copy | HIGH | CWE-61, CWE-59 | — |
| `SEC-D1D` | insecure-write-to-predictable-shared-path | MEDIUM | CWE-377, CWE-59 | — |

**SEC-D2 · ssrf**

SEC-D2B for a user-influenced fetch with no allow-list (the precursor). SEC-D2A only when internal reach or an allow-list bypass is demonstrated.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-D2A` | server-side-request-forgery-to-internal-service | HIGH | CWE-918 | — |
| `SEC-D2B` | unvalidated-url-fetch-target-ssrf-precursor | LOW | CWE-918 | — |

### SEC-E · supply-chain-and-build-integrity

Third-party code entering the build or runtime: dependency state (E1), pinning of what is fetched (E2), code executed without verification (E3). Choose E1 for what is resolved, E2 for how it is referenced, E3 for how it is executed.

**SEC-E1 · dependency-management**

SEC-E1B is a version with a published advisory, SEC-E1D an unmaintained dependency with no advisory, SEC-E1C a pinned version with no integrity hash, SEC-E1A an update bot with no cooldown.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-E1A` | dependabot-missing-cooldown-period | MEDIUM | CWE-1357 | — |
| `SEC-E1B` | known-vulnerable-dependency | MEDIUM | CWE-1104, CWE-937 | — |
| `SEC-E1C` | missing-lockfile-integrity-hash | MEDIUM | CWE-494, CWE-1357 | — |
| `SEC-E1D` | abandoned-unmaintained-dependency | LOW | CWE-1104 | — |

**SEC-E2 · pinning-and-provenance**

SEC-E2A is an unpinned package or image install, SEC-E2B a mutable CI action ref, SEC-E2C a floating branch of third-party source. Floating scanner rulesets are SEC-G2C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-E2A` | unpinned-build-dependency-install | HIGH | CWE-1357, CWE-829 | — |
| `SEC-E2B` | mutable-ci-action-reference | MEDIUM | CWE-829, CWE-1357 | — |
| `SEC-E2C` | unpinned-third-party-source-reference | MEDIUM | CWE-829 | — |

**SEC-E3 · unverified-code-execution**

SEC-E3A is untrusted build files executed by design, SEC-E3B a binary download with no checksum or signature, SEC-E3C a remote script piped to a shell.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-E3A` | arbitrary-code-execution-via-untrusted-build-file | CRITICAL | CWE-94, CWE-829 | — |
| `SEC-E3B` | unverified-binary-download-no-integrity-check | MEDIUM | CWE-494, CWE-345 | — |
| `SEC-E3C` | unverified-remote-script-execution-curl-pipe-shell | MEDIUM | CWE-494, CWE-829 | — |

### SEC-F · robustness-under-adversarial-input

Failures an adversary can trigger with crafted input: unhandled exceptions and security-relevant swallows (F1), and resource exhaustion (F2). Per SCHEMA routing, internally or systemically triggered failures go to OPS, and ordinary error swallowing goes to COD-B2C.

**SEC-F1 · exception-handling**

SEC-F1A for crashes an attacker can trigger (denial of service). SEC-F1B only when a swallowed exception hides a security-relevant failure; generic swallows are COD-B2C and fail-open controls are ARC-F2E.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-F1A` | crash-on-malformed-input | MEDIUM | CWE-248, CWE-755 | — |
| `SEC-F1B` | silent-exception-swallowing | LOW | CWE-390, CWE-703 | — |

**SEC-F2 · resource-management**

SEC-F2A for an unbounded read of an outbound response that an attacker can influence. Inbound request size and ReDoS are SEC-H4B and SEC-H4A. A missing timeout with an internal or systemic trigger is OPS-A1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-F2A` | unbounded-external-response-read | MEDIUM | CWE-400, CWE-770 | — |

### SEC-G · security-tooling-and-scan-integrity

Integrity of the security tooling itself: triage fidelity (G1), scan coverage (G2), security testing and governance (G3). Use G when the defect makes security review under-report or mis-classify, not when the defect is itself exploitable.

**SEC-G1 · severity-and-triage-fidelity**

SEC-G1B for an imprecise or inconsistent CWE/classification mapping. Severity-vs-confidence conflation and hardcoded severity are COD-C1A and COD-C1B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-G1B` | tool-citation-cwe-mismatch | LOW | — | — |

**SEC-G2 · scan-coverage-integrity**

SEC-G2A is a security surface never routed to the security reviewer, SEC-G2B a scan that silently loses coverage at runtime, SEC-G2C an unpinned remote ruleset.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-G2A` | security-surface-not-routed-to-review-lens | HIGH | — | — |
| `SEC-G2B` | silent-scan-coverage-loss | MEDIUM | CWE-778 | — |
| `SEC-G2C` | unpinned-scan-ruleset | LOW | CWE-1357 | — |

**SEC-G3 · security-testing-and-governance**

SEC-G3B is a missing negative test for a security guard, SEC-G3C a security invariant enforced only by assert, SEC-G3D no vulnerability-disclosure policy. Use ARC-D3B instead of G3D when docs promise a disclosure process that is absent.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-G3B` | insufficient-negative-test-coverage-for-security-guard | LOW | CWE-1120 | — |
| `SEC-G3C` | security-invariant-enforced-only-via-assert | LOW | CWE-617 | — |
| `SEC-G3D` | missing-vulnerability-disclosure-policy | INFO | — | — |

### SEC-H · web-session-and-browser-boundary

Web-application boundaries: session lifecycle (H1), cross-site request controls (H2), token and federation validation (H3), and adversarial request processing (H4: ReDoS, unbounded inbound size and untrusted Host headers, from any entry point, not only browsers). An outbound response read with no bound is SEC-F2A.

**SEC-H1 · session-management**

SEC-H1A is a session id not rotated at login, SEC-H1B missing cookie flags, SEC-H1C no expiry or invalidation.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-H1A` | session-fixation | HIGH | CWE-384 | — |
| `SEC-H1B` | missing-secure-cookie-flags | MEDIUM | CWE-614 | — |
| `SEC-H1C` | missing-session-expiry | MEDIUM | CWE-613 | — |

**SEC-H2 · cross-site-request**

SEC-H2A is missing CSRF protection, SEC-H2B permissive CORS, SEC-H2C an open redirect, SEC-H2D no frame protection. SEC-H2E is a postMessage handler with no exact origin check.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-H2A` | csrf-missing-token-protection | HIGH | CWE-352 | — |
| `SEC-H2B` | cors-misconfiguration | MEDIUM | CWE-942 | — |
| `SEC-H2C` | open-redirect | MEDIUM | CWE-601 | — |
| `SEC-H2D` | missing-frame-protection-clickjacking | LOW | CWE-1021 | — |
| `SEC-H2E` | postmessage-origin-not-validated | MEDIUM | CWE-346, CWE-940 | — |

**SEC-H3 · token-and-federation**

SEC-H3A is a JWT algorithm chosen by the token header, SEC-H3C missing exp/aud/iss checks, SEC-H3B an OAuth redirect_uri matching gap (an app-level open redirect is SEC-H2C). SEC-H3D is an external identity bound to a local account by a non-unique key.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-H3A` | jwt-algorithm-confusion | HIGH | CWE-347 | — |
| `SEC-H3B` | oauth-redirect-uri-validation-gap | HIGH | CWE-601 | — |
| `SEC-H3C` | jwt-missing-expiry-or-audience-validation | MEDIUM | CWE-613 | — |
| `SEC-H3D` | external-identity-bound-by-insufficient-key | HIGH | CWE-287 | — |

**SEC-H4 · adversarial-request-processing**

SEC-H4A is a catastrophic-backtracking regex run on attacker input, SEC-H4B an unbounded inbound body, upload or decompression. Outbound response size is SEC-F2A. SEC-H4C is an untrusted Host or forwarded header used to build absolute URLs.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `SEC-H4A` | redos-catastrophic-backtracking | MEDIUM | CWE-1333 | — |
| `SEC-H4B` | unbounded-request-size | MEDIUM | CWE-400 | — |
| `SEC-H4C` | untrusted-host-header-used-for-absolute-urls | MEDIUM | CWE-644, CWE-640 | — |

## TST — testing

TST covers defects in test code and test infrastructure: behaviour no test exercises, assertions too weak to fail, tests that are non-hermetic, nondeterministic or silently skipped, fixtures that rot or misrepresent reality, and suite organisation that hides or drops tests. Choose TST when the question is whether the tests would catch a regression. When the production code is itself wrong, cite COD or SEC (a security guard's missing negative test is SEC-G3B); when CI never schedules a test path, cite ARC-C1C. When a defect that also has a production-code home (an unclosed handle COD-A1A, a missing timeout OPS-A1A, an inline import QAL-B1B) is found in test code, cite the TST code and do not cite the production code plus a test-scope modifier. Look in A (what is untested), B (what assertions check), C (test structure and doubles), D (cleanup and paths), E (fixtures), F (skips, determinism, pass signals) and G (suite-wide organisation; G3 is a residual, so check A, B, E and F first).

### TST-A · coverage

Coverage: behaviour or paths that no test exercises. Use A1 when a whole unit (script, function, entrypoint) has no test, A2 when a tested unit has an unexercised branch, A3 when tests exist but only in mocked or narrow scenarios, and A4 when test tooling consumes tool or fixture output without validating it. If a test exists but its assertion is weak, go to area B instead.

**TST-A1 · untested-units**

Whole units with no test: a script (TST-A1A), a function or method (TST-A1B), a function that persists or recovers durable state (TST-A1C), or CLI flag/entrypoint wiring (TST-A1D). Choose TST-A1C over TST-A1B only when the untested unit writes or restores durable state. A single untested branch, error handler or default arm inside a tested unit is A2 (TST-A2B/TST-A2C), even when it is reported as 'untested function'.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-A1A` | zero-coverage-script | HIGH | — | — |
| `TST-A1B` | uncovered-function-or-method | MEDIUM | — | — |
| `TST-A1C` | untested-critical-recovery-function | MEDIUM | — | — |
| `TST-A1D` | untested-cli-flag-or-entrypoint-wiring | LOW | — | — |

**TST-A2 · partial-branch-coverage**

Unexercised branches inside a tested unit: error handlers (TST-A2B), fallback/default arms (TST-A2C), malformed or boundary input (TST-A2D), enum/mapping arms beyond one case (TST-A2E), the false side of a boolean gate (TST-A2F), and registry-wide invariants that new members escape (TST-A2A). TST-A2C is easily confused with TST-A2B (default vs error path), and TST-A2E with TST-A3C (mapping arms vs scenario combinations). An untested exit-code remap is currently TST-G3A, the narrow form of TST-A2B. An untested negative path of a security guard is SEC-G3B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-A2A` | growth-blind-invariant-check | MEDIUM | — | — |
| `TST-A2B` | untested-error-handling-path | MEDIUM | — | — |
| `TST-A2C` | untested-fallback-default-branch | MEDIUM | — | — |
| `TST-A2D` | untested-malformed-or-boundary-input | MEDIUM | — | — |
| `TST-A2E` | single-case-enum-mapping-coverage | LOW | — | — |
| `TST-A2F` | untested-negative-boolean-branch | LOW | — | — |

**TST-A3 · shallow-scenario-coverage**

Tests exist but in unrealistic scenarios: the integration path is only mocked (TST-A3A), a planted fixture's expected detection is never asserted (TST-A3B), or only a sliver of the supported configuration matrix runs (TST-A3C). A security-critical path tested only in-process is TST-G3E; CI never running the integration tests is ARC-C1C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-A3A` | mocked-or-absent-integration-path | MEDIUM | — | — |
| `TST-A3B` | unverified-planted-fixture-detection | MEDIUM | — | — |
| `TST-A3C` | narrow-scenario-matrix | LOW | — | — |

**TST-A4 · tooling-and-output-validation**

Test tooling that trusts its inputs: subprocess output consumed without checking format or success (TST-A4A), tool/fixture output never validated against a schema (TST-A4B), and fixture-presence checks that silently skip (TST-A4C). TST-A4C vs TST-E1A is silence vs a loud-but-misleading I/O error; TST-A4B vs TST-G3D is output schema vs hand-built fixture shape.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-A4A` | unvalidated-subprocess-output-format | MEDIUM | — | — |
| `TST-A4B` | unvalidated-tool-output-schema | MEDIUM | — | — |
| `TST-A4C` | unenforced-fixture-presence-check | LOW | — | — |

### TST-B · assertion-quality

Assertion quality: a test runs the code but its assertions would not fail on a real regression. Use B1 for assertions that are real but insufficient, B2 for assertions that cannot fail or cover nothing, B3 for assertions that fail for the wrong reason or can be satisfied by editing the expectation. TST-G3F is the residual weak-assertion code when no B code fits.

**TST-B1 · weak-and-incomplete-assertions**

Real but insufficient assertions: wrong property (TST-B1A), substring instead of structure (TST-B1B), presence/truthiness only (TST-B1C), mock called but key argument unchecked (TST-B1D), no positive assertion at all (TST-B1E), and a universal invariant checked on one example (TST-B1F). TST-B1C vs TST-B1E vs TST-B1A is the common confusion; TST-G3F is the residual.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-B1A` | regression-test-verifies-wrong-property | MEDIUM | — | — |
| `TST-B1B` | substring-instead-of-structural-assertion | MEDIUM | — | — |
| `TST-B1C` | truthy-or-presence-only-assertion | MEDIUM | — | — |
| `TST-B1D` | unverified-critical-mock-argument | MEDIUM | — | — |
| `TST-B1E` | missing-positive-assertion | LOW | — | — |
| `TST-B1F` | universal-invariant-only-example-tested | LOW | — | — |

**TST-B2 · vacuous-and-tautological-tests**

Assertions that cannot fail or verify nothing: tautologies (TST-B2A), tests whose every environment branch is vacuous (TST-B2B), loops that assert on only some iterations (TST-B2C), and assertions whose logic is inverted (TST-B2D). TST-B2B vs TST-F1B: B2B passes without checking anything, F1B skips.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-B2A` | always-true-assertion | HIGH | — | — |
| `TST-B2B` | environment-branch-vacuous-test | MEDIUM | — | — |
| `TST-B2C` | incomplete-loop-assertion-coverage | MEDIUM | — | — |
| `TST-B2D` | inverted-logic-assertion | MEDIUM | — | — |

**TST-B3 · fragile-and-gameable-assertions**

Fragile or gameable assertions: index lookups that raise instead of failing cleanly (TST-B3A), and golden snapshots with no regeneration or provenance discipline, which can be 'fixed' by editing the expected file (TST-B3B). A substring check on stringified output is TST-B1B. Hand-built fixtures never validated against an authoritative schema are TST-G3D.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-B3A` | unsafe-index-based-assertion | HIGH | — | — |
| `TST-B3B` | unmanaged-golden-snapshot-assertion | LOW | — | — |

### TST-C · test-design

Test design: how individual tests and their doubles are built. C1 discovery (tests that never run), C2 duplication and module size, C3 names and inputs that mislead about what is tested, C4 test-double fidelity, C5 local hygiene inside test files. Suite-wide convention drift belongs in area G.

**TST-C1 · discovery-and-organization**

Tests that exist but are never collected: defined after a `__main__` guard (TST-C1A) or outside the runner's discovery pattern (TST-C1B). Production code after a misplaced guard is COD-E2A. A misplaced guard after which every test is still collected by the project's supported runner is QAL-F2B, not TST-C1A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-C1A` | test-defined-after-main-guard | MEDIUM | — | — |
| `TST-C1B` | undiscoverable-test-function | LOW | — | — |

**TST-C2 · duplication-and-reuse**

Duplication and size inside the test tree: one oversized module of unrelated cases (TST-C2A) and behavioural helpers or fakes reimplemented across cases (TST-C2B). Inert scaffolding duplicated across files is TST-G1B; duplicated literals are TST-G2D.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-C2A` | monolithic-test-module | MEDIUM | CWE-710 | — |
| `TST-C2B` | duplicated-test-helper-across-cases | LOW | — | — |

**TST-C3 · naming-and-intent-mismatch**

Names and inputs that misrepresent what a test covers: an input production can never produce (TST-C3A), a test name that over-claims (TST-C3B), a helper whose name inverts its semantics (TST-C3C), and a misnamed test file or class (TST-C3D). TST-C3A vs TST-E2D: C3A is one test's input, E2D a shared fixture's realism.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-C3A` | unrepresentative-test-input | MEDIUM | — | — |
| `TST-C3B` | misleading-test-name | LOW | — | — |
| `TST-C3C` | misnamed-helper-inverted-semantics | LOW | CWE-710 | — |
| `TST-C3D` | misnamed-test-artifact | LOW | CWE-561, CWE-1041 | — |

**TST-C4 · test-double-fidelity**

Test doubles: an incomplete double that silently masks behaviour (TST-C4A), inconsistent mocking idioms (TST-C4B), mocks that assert internal calls instead of outputs (TST-C4C), and doubles with no stated contract (TST-C4D). TST-C4C is the opposite failure of TST-B1D (over-specifying internals vs under-checking a critical argument).

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-C4A` | incomplete-test-double-masks-behavior | MEDIUM | — | — |
| `TST-C4B` | inconsistent-mocking-pattern | MEDIUM | CWE-710, CWE-1099 | — |
| `TST-C4C` | mock-asserts-internal-behavior-not-output | LOW | — | — |
| `TST-C4D` | undocumented-test-double-contract | LOW | — | — |

**TST-C5 · test-hygiene-and-setup**

Local hygiene inside a test file: a symbol used but not imported (TST-C5A), an over-engineered fixture builder (TST-C5B), imports inside test bodies (TST-C5C), and unexplained literals (TST-C5D). Suite-wide import-convention drift is TST-G2A. In test code cite the TST code even though QAL-F1B and QAL-B1B carry test-code examples of TST-C5A and TST-C5C; the production-code forms are QAL-F1B, QAL-B1B and QAL-A2C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-C5A` | missing-import-for-referenced-symbol | MEDIUM | — | — |
| `TST-C5B` | overengineered-fixture-builder | MEDIUM | — | — |
| `TST-C5C` | nonstandard-import-placement | LOW | — | — |
| `TST-C5D` | unexplained-magic-value-in-test | LOW | — | — |

### TST-D · isolation-hermeticity

Isolation and hermeticity: a test leaks state or depends on where and how it is run. D1 is state and resources a test fails to restore or release; D2 is filesystem paths that tie the test to a cwd or a shared location. Order-dependent outcomes caused by the leak are TST-F2C.

**TST-D1 · state-and-resource-cleanup**

State and resources not cleaned up: hand-rolled patch/restore instead of a scoped patcher (TST-D1A), file handles left open (TST-D1B), and os.environ mutated without restore (TST-D1C). The production-code leak is COD-A1A; the resulting order-coupling is TST-F2C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-D1A` | manual-state-patch-without-context-manager | MEDIUM | — | — |
| `TST-D1B` | unclosed-file-handle | MEDIUM | — | — |
| `TST-D1C` | unscoped-env-var-mutation | MEDIUM | — | — |

**TST-D2 · filesystem-path-hermeticity**

Paths that break hermeticity: fixture paths resolved against the invocation cwd (TST-D2A) and hardcoded shared temp paths (TST-D2B). A machine-specific absolute path baked into fixture DATA is TST-E2C; the production-code wrong-base path is COD-E2B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-D2A` | cwd-relative-fixture-path | MEDIUM | CWE-710 | — |
| `TST-D2B` | hardcoded-shared-tmp-path | MEDIUM | — | — |

### TST-E · fixtures-test-data

Fixtures and test data: the files and records tests load. E1 is fixture lifecycle (missing-without-validation, orphaned); E2 is whether fixture content is faithful to what production sees. A presence check that silently skips is TST-A4C.

**TST-E1 · fixture-hygiene**

Fixture lifecycle: tests that assume a fixture exists and fail with a misleading I/O error (TST-E1A) and fixtures no test consumes (TST-E1B). Silent skipping on absence is TST-A4C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-E1A` | unvalidated-fixture-existence-assumption | HIGH | — | — |
| `TST-E1B` | orphaned-unused-fixture | LOW | CWE-561 | — |

**TST-E2 · fixture-fidelity-and-drift**

Fixture fidelity: degenerate empty/placeholder values (TST-E2A), lockfile drift inside fixture projects (TST-E2B), machine-specific absolute paths in fixture data (TST-E2C), and synthetic data that could never occur (TST-E2D). Hand-built fixtures never validated against the authoritative schema are TST-G3D; a single test's unreachable input is TST-C3A.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-E2A` | degenerate-fixture-values | MEDIUM | — | — |
| `TST-E2B` | fixture-lockfile-version-drift | MEDIUM | — | — |
| `TST-E2C` | hardcoded-machine-specific-path-in-fixture-data | LOW | — | — |
| `TST-E2D` | unrealistic-synthetic-fixture-data | LOW | — | — |

### TST-F · flakiness-determinism

Flakiness and determinism: whether a green result means the tests ran and passed. F1 covers skips (environment-gated or unconditional), environment gates and nondeterministic inputs (randomness, clock, network); F2 covers pass signals that cannot tell 'passed' from 'nothing ran', or that depend on test order. A subprocess test that can hang with no timeout is currently homed at TST-G3B.

**TST-F1 · skip-and-environment-gated-execution**

Skip and environment-gated execution plus nondeterministic inputs: chained skip guards that make a test near-permanently skipped (TST-F1A), a single environment/tool gate (TST-F1B), an unexpected outcome converted to a skip (TST-F1C), unseeded randomness (TST-F1D), wall-clock dependence (TST-F1E), live calls to external services (TST-F1F), and a test disabled or allowed to fail on every run by a static marker (TST-F1G). TST-F1A vs TST-F1B is a chain vs a single gate. A vacuous body that passes on every branch is TST-B2B, and a fixture-presence check that silently skips is TST-A4C. A subprocess test that can hang with no timeout is TST-G3B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-F1A` | cascading-skip-guard-chain | HIGH | — | — |
| `TST-F1B` | environment-gated-test-execution | MEDIUM | — | — |
| `TST-F1C` | unexpected-outcome-silently-skipped | MEDIUM | — | — |
| `TST-F1D` | unseeded-randomness-dependent-test | MEDIUM | — | — |
| `TST-F1E` | wall-clock-dependent-test | MEDIUM | — | — |
| `TST-F1F` | unisolated-external-service-call | LOW | — | — |
| `TST-F1G` | test-unconditionally-disabled | LOW | — | — |

**TST-F2 · ambiguous-pass-signals**

Ambiguous pass signals: a test-selection filter never checked to match anything (TST-F2A), an exit code that reads 'no tests ran' as success (TST-F2B), and outcomes that depend on test execution order (TST-F2C). TST-F2A and TST-F2B often co-occur; cite F2A when the cause is the selector, F2B when it is the exit-code interpretation.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-F2A` | unverified-test-selection-filter | HIGH | — | — |
| `TST-F2B` | exit-code-conflates-pass-with-no-op | MEDIUM | — | — |
| `TST-F2C` | test-order-coupling | MEDIUM | — | — |

### TST-G · suite-architecture

Suite architecture: suite-wide structure and convention rather than one test. G1 is how the suite is organised and imported, G2 is consistency across test files, G3 holds residual verification gaps (several of which have a more specific home in areas A, B, E or F; check those first).

**TST-G1 · organization**

Organisation: sys.path injection to import the code under test (TST-G1A), fixture scaffolding redefined across files (TST-G1B), and unit and integration tests mixed with no separation (TST-G1C). The production-code import hack is ARC-A2C; behavioural helper duplication is TST-C2B.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-G1A` | test-suite-sys-path-import-hack | HIGH | CWE-710, CWE-1041 | — |
| `TST-G1B` | test-fixture-scaffolding-duplicated-across-files | MEDIUM | CWE-1041 | — |
| `TST-G1C` | unit-and-integration-tests-not-separated | MEDIUM | CWE-710 | — |

**TST-G2 · hygiene-and-consistency**

Consistency across test files: import convention (TST-G2A), duplicated test literals (TST-G2D), assertion style (TST-G2E), and missing module documentation (TST-G2F). Mocking-idiom drift is TST-C4B; a single file's inline import is TST-C5C.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-G2A` | inconsistent-import-convention-in-test-methods | MEDIUM | CWE-710 | — |
| `TST-G2D` | hardcoded-test-constant-duplicated | LOW | CWE-1041 | — |
| `TST-G2E` | inconsistent-assertion-style-in-test-suite | LOW | CWE-710 | — |
| `TST-G2F` | missing-test-module-documentation | LOW | CWE-1059 | — |

**TST-G3 · coverage-and-verification-gaps**

Residual verification gaps: an exit-code remap never exercised (TST-G3A), a subprocess test with no timeout (TST-G3B), hand-built fixtures never validated against the authoritative source (TST-G3D), a security path only unit-tested (TST-G3E), and the residual weak assertion (TST-G3F). Prefer TST-A2B over TST-G3A, TST-A3A over TST-G3E and the specific TST-B codes over TST-G3F when they fit.

| Code | Issue | Severity | CWE | Notes |
|---|---|---|---|---|
| `TST-G3A` | exit-code-remap-path-never-exercised-by-tests | MEDIUM | — | — |
| `TST-G3B` | long-running-subprocess-test-has-no-timeout | MEDIUM | CWE-400 | — |
| `TST-G3D` | test-fixture-not-validated-against-authoritative-source | MEDIUM | — | — |
| `TST-G3E` | security-critical-path-only-unit-tested-never-e2e | LOW | — | — |
| `TST-G3F` | weak-test-assertion-doesnt-verify-real-behavior | LOW | — | — |

