# Changelog

All notable changes to the OCRDb taxonomy. Codes are held stable per release but may change before 1.0 (pre-1.0); see SCHEMA.md stability contract.

## [Unreleased]

- **Schema: `owasp.agentic_2026`.** The `owasp` crosswalk gains a key for the *OWASP Top 10 for Agentic Applications for 2026* (OWASP GenAI Security Project, December 2025): a list of `ASI01`–`ASI10` (SCHEMA "`owasp`"). `tools/validate.py` now checks the whole `owasp` mapping: only known keys, `top10_2025` is `A01`–`A10`, `asvs` and `agentic_2026` are non-empty lists of unique, well-formed IDs. The two older keys are still unused, so no data changed for them (#50).
- **AGT mapped to OWASP ASI.** 6 of the 16 AGT codes now carry `owasp.agentic_2026`, each checked against the entry's official description and examples: AGT-A1A and AGT-A1B to ASI01 Agent Goal Hijack (A1B as its exposure precursor, noted on the entry), AGT-B1B to ASI02 Tool Misuse and Exploitation and ASI09 Human-Agent Trust Exploitation, and AGT-B1C, AGT-B1D and AGT-E1B to ASI02. The other 10 are left unmapped because no ASI entry matches them exactly: AGT-B1A, AGT-C1A–C1D, AGT-D1A–D1C, AGT-E1A and AGT-F1A (#50).
- **SEC and DAT mapped to OWASP ASVS 5.0.0.** 49 codes now carry `owasp.asvs`: 48 of the 87 SEC codes and DAT-D1B. Each requirement was checked one at a time against its text in the official 5.0.0 release and cited as `v5.0.0-<chapter>.<section>.<requirement>`, and only exact matches are listed. A code that names several cases lists one requirement per case. 14 codes are only partly covered, for example the reset and invite tokens of SEC-C2D. A heuristic code maps like its demonstrated form (SEC-A1B like SEC-A1A). The other 74 SEC, DAT and OPS codes stay unmapped, each with a recorded reason. ASVS covers web-application security, so most data and operations codes have no counterpart, and the README now says so (#50).
- **ISO-5055 measures, derived from CWE.** 58 codes now carry `iso5055_measure`, derived from their `cwe` through CISQ's published list of the ISO/IEC 5055 measures (it-cisq.org/coding-rules, read 2026-12-24). A measure is derived from parents and contributing children, by exact CWE ID. The list is committed as `tools/iso5055_cisq.json` with its source and notice. `tools/validate.py` checks the field both ways, so it cannot drift from `cwe`, and enforces the vocabulary `security`, `reliability`, `performance-efficiency`, `maintainability`. MITRE CWE view 1305 is kept as a cross-check: every parent it lists must be in CISQ's list. The README says the measure is derived, has not been checked against the ISO text, and is not a claim of ISO conformance (#50).
- **Schema: `wcag`; ACC mapped to WCAG 2.2.** A new `wcag` field lists the WCAG success criteria a code's defect fails, by number (SCHEMA "`wcag`"; source: W3C Recommendation WCAG 2.2, 12 December 2024). 10 of the 11 ACC codes now carry it, each taken only from the criteria the code's own text already cites as what it violates, and each number and title checked against the Recommendation. ACC-A2B cites none and stays unmapped. Criteria a code names only as a neighbour or exclusion are not listed: ACC-E1A's 1.4.3/1.4.11 and ACC-F1A's 2.3.1 (exclusions), and ACC-F1A's 2.2.2 (a neighbour, the proposed split code). `tools/validate.py` checks the form (#50).
- **A check that the docs name only crosswalks the catalog carries.** `tools/check_standards.py` runs under `make lint`. It fails, naming the file, the line and the standard, when README.md or CHANGELOG.md names a crosswalk standard from the tool's registry that no active code carries in its field. The registry has six rows, one per crosswalk field: `cwe`, `owasp.asvs`, `owasp.agentic_2026`, `owasp.top10_2025`, `iso5055_measure` and `wcag`. Standards cited only as references, and formats such as SARIF, are not crosswalks. A test pins the registry, and the pattern for the `top10_2025` list never matches the agentic one, whatever the case of its "for". Names are matched across line breaks, so a hard-wrapped name is still found. The README no longer names the still-empty `top10_2025` field, which SCHEMA documents (#50).

## [0.7.0] - 2026-12-10

Schema and content from the one-time 0.7.0 fit audit: one audit seat and one adversarial verify seat per domain over v0.6.0. The raw outputs are in the private ocrdb-docs repo (`audits/0.7.0-fit-audit/`). No code was renamed, moved, split or merged, and no `default_severity` changed: structural changes wait for the 0.8.0 overhaul. The X0X gap codes are listed at the end of this section.

- **Schema: helper text at every level.** A domain `guide`, an area `guide`, and per-category `category_guides`: short routing text for review agents, broad at the top and pointing lower (SCHEMA "Guides"). Every domain, area and category now carries one.
- **Schema: `severity_range` per entry.** `{floor, ceiling, raise_when, lower_when}`. A grade above or below the default is permitted only through a rung that names an observable condition (SCHEMA "`severity_range`"), so a reviewer cannot promote an instance without an explicit carve-out. All 398 entries carry one (and so do the 59 gap codes below). 280 are locked at the default ceiling and 118 permit a raise.
- **Grading bar: "a user blocked from completing a task" is HIGH+.** The R2 bar gains an accessibility and usability blocking clause. ACC-A1B, ACC-B1B, ACC-C1A and ACC-D1A may now be raised to HIGH on a concrete blocking condition, such as a required field with no accessible name on the only sign-in path.
- **`criteria`** added to the 269 entries that had none, and rewritten for 43 whose text was weak. Every entry now has criteria.
- **`see_also`** changed on 372 entries. Every link is reciprocal, and 2 links that weren't real neighbours were removed.
- **TST: routing rule for test code.** TST content now uses the TST verifier's final pass: the first one was superseded after the audit was committed. The TST domain guide states the routing rule: a defect found in test code that also has a production-code home (an unclosed handle COD-A1A, a missing timeout OPS-A1A, an inline import QAL-B1B) is cited with the TST code, not the production code plus the test-scope modifier. TST-A3B no longer routes "no tool can detect the planted pattern" to SEC-G2B, which covers a tool losing coverage, not a capability it never had. 43 TST entries take verifier revisions (was 32), and 5 cross-domain TST links that weren't real neighbours were dropped from the additions (1 added).
- **Validator.** `tools/validate.py` checks guide text, `category_guides` keys, criteria text, and every `severity_range` rule.
- **SCHEMA** documents the `proof-backed` provenance value, which the validator already accepted.

### Added — release asset (guide file)

- **`ocrdb-<ver>-guide.tsv`**, written by the build next to the bundle: the guide hierarchy as a greppable TSV, one row per domain, area, category and code, hierarchical key first (`SEC`, `SEC-A`, `SEC-A1`, `SEC-A1A`), tab-separated, one line per record. Agents grep it instead of loading the catalog. The format is panopticon's `render_guide_tsv` and the output is byte-identical to it for the same bundle (`tools/build_guide.py`; a golden file from panopticon pins it in the tests). A catalog with no guides gets no guide file.
- **Guides in the catalog views.** `CATALOG.md` and the HTML catalog show the domain, area and category guides under their headings; the HTML adds a category subheading where a category has a guide. A catalog with no guides renders as before. The menus, the prompt-facing form, carry the domain guide only and point at the guide file for area and category guidance.

### Added — catalog (X0X gap codes, 398 → 457)

59 codes: COD 41, SEC 13, ACC 3, LNG 1, TST 1. Method: the 2026-12-10 re-harvest pooled 5,369 X0X filings ("no code fits") from 234 review reports and clustered them into 681 clusters. The 145 strong gaps, each on at least 3 target repositories, were verified adversarially against the catalog, which left 109 proposals. These 59 are tier 1: high confidence and filed on at least 5 distinct targets. Each new code carries `provenance: [corpus]`, `recurrence` (distinct targets), a definition, `criteria` that names its nearest neighbours, reciprocal `see_also`, and a `severity_range`. None of the 59 turned out to be covered by an existing code.

- **New COD area H, expression-and-operand-logic** (owner-approved 2026-12-10). H1 operand-selection holds `COD-H1A wrong-operand-or-argument-used` and `COD-H1B computed-result-discarded-original-used`. H2 condition-and-operator-logic holds `COD-H2A inverted-condition-or-operator`, `COD-H2B constant-or-contradictory-condition` and `COD-H2C operator-precedence-changes-result`.
- **New categories in existing areas.** COD-C4 literal-and-reference-integrity (C4A–C4C), COD-C5 absence-and-default-semantics (C5A–C5C), COD-D4 parameter-handling (D4A–D4B), COD-E3 branch-coverage (E3A–E3B), COD-E4 accumulation-and-identity (E4A–E4C), ACC-A2 state-and-semantics-fidelity (A2A–A2B), LNG-D2 catalog-value-integrity (D2A), and SEC-A5 non-sql-query-injection (A5A).
- **Codes added to existing categories.** COD-A1C/A1D/A1E (memory leak, use-after-free, unbalanced paired operation; A1B is a retired letter and stays unused), COD-A2D, COD-B2G, COD-C2E/C2F/C2G, COD-D3D/D3E/D3F/D3G, COD-E1C/E1D/E1E/E1F, COD-E2C/E2D/E2E, COD-F2D, COD-F3F, COD-G1E, COD-G2E, ACC-B1C, SEC-B3D/B3E/B3F, SEC-C1G, SEC-C2D/C2E, SEC-C3D/C3E, SEC-D1D, SEC-H2E, SEC-H3D, SEC-H4C and TST-F1G.
- **Neighbours.** 121 existing entries gain the reciprocal `see_also` back-link. 38 gain a one-clause boundary in `criteria` that names the new code. Among them, QAL-A2B and QAL-C2E no longer route wrong-result precedence or misspelt lookups to COD-X0X: they now point at COD-H2C and COD-C4B/COD-D3D. No neighbour's `name` or `default_severity` changed.
- **Guides.** The guides that route to the new codes now name them: the COD, ACC and LNG domain guides; the area guides of COD-A, C, D, E and H, ACC-A and B, LNG-D, SEC-A, B and H, and TST-F; and the affected category guides in COD, ACC, LNG, SEC, TST and QAL (QAL-A2 likewise drops its COD-X0X pointer).
- **Stability.** All 398 prior codes are byte-identical on `name` / `default_severity`. 0 changed, 59 added, 0 removed. `validate.py --baseline build/ocrdb-0.6.0.json`: 0 errors.

## [0.6.0] - 2026-10-26

Entry-point release. FRN and LGL were admitted and calibrated over two rounds. FRN is absorbed into COD with 3 gap codes (395 → 398), and LGL holds at provisional. The stability contract holds: all 395 prior codes are byte-identical on `name` / `default_severity` against 0.5.1. 0 changed, 3 added, 0 removed. `validate.py`: 0 errors.

Verdict records: `ocrdb-docs/calibration/0.6.0-r1-panel-2026-08-27/verdict-r1.md` (round 1) and `ocrdb-docs/calibration/0.6.0-r2-panel-2026-10-26/verdict-r2.md` (round 2).

### Added — catalog (FRN absorb)

Each code is the FRN skeleton code with the strongest *homeless* evidence: G3-upheld findings that reviewers said no approved code fits, pooled over R1 + R2, on 8 or more of the 10 targets.

- `COD-B2F unguarded-web-storage-access` (LOW). A Web Storage call with no handling for `SecurityError` / `QuotaExceededError`, so blocked or full storage breaks a render, boot or persistence path. From FRN-C1B: 40 survivors, 31 homeless, 9 targets.
- `COD-F2C unbounded-collection-rendered-in-one-pass` (MEDIUM). A collection that grows with user data is rendered whole in one interaction, with no paging, virtualisation or cap. From FRN-D1A: 25 survivors, 23 homeless, 8 targets.
- `COD-F3E async-action-without-in-flight-guard` (MEDIUM). A user-triggered async action can be activated again while the first is still in flight, issuing duplicate side effects. From FRN-B1B: 20 survivors, 17 homeless, 8 targets.

### Changed — catalog

- The new codes carry `criteria` (qualification plus nearest-neighbour exclusion) and reciprocal `see_also`, to the 0.5.1 bar.
- Their neighbours gain the reciprocal side and, where they had none, a `criteria` naming the boundary: `COD-B2C` ↔ `COD-B2F`, `COD-F2B` / `QAL-G2A` / `OPS-D1B` ↔ `COD-F2C`, and `COD-F1B` / `COD-F1C` ↔ `COD-F3E`.

### Changed — domain ladder

- **FRN and LGL admitted** at the 0.6.0 entry point as calibration skeletons, outside `domains/*.yml`.
- **FRN → draft.** It cleared every 0.6.0-R1 round-1 gate: 129 adversarially upheld findings, breadth 7 of 7 core targets, independence on 6 targets, and 4 areas with ≥ 2 codes each. Verdict record: `ocrdb-docs/calibration/0.6.0-r1-panel-2026-08-27/verdict-r1.md`.
- **LGL holds at provisional.** It failed only the domain-shape gate: areas A and C surfaced one code each. 0.6.0-R2 re-probes them.
- **FRN → absorbed into COD** (round 2, 0.6.0-R2, mid-tier reproduction). It passed six of the seven criteria: fit 96.0%, breadth 10/10, 4 families, homelessness 58.4% (bar 51.9%), 4 rich areas, and tier reproduction. It failed the rate criterion: FRN survivors per target were 0.33 of the DAT control, against a bar of 0.50. The SEC positive-detection control passed on 4 of 4 anchors, so the failure is conclusive. Unlike MOC/CMP, FRN did not resolve to an existing home. The absorb therefore adds only the three codes above, and the rest of the FRN evidence stands for a re-proposal at 0.8.0.
- **LGL is one area.** 0.6.0-R2 re-probed areas A and C on four targets chosen for that surface. Every new survivor was LGL-B, and pooled over R1 + R2 only one area (LGL-B) has two or more codes. LGL stays provisional. The 0.8.0 proposal is a narrowed LGL-B (attribution and notices). Its findings are 88.6% homeless, so there is no approved home to absorb it into.

## [0.5.1] - 2026-09-02

Patch release: the 0.5.0 codes get the `criteria` / `see_also` boundary encoding the 0.5.0 notes described but the catalog did not carry, plus a governance-doc consistency pass (#31). All 395 codes stay byte-identical on `name`/`default_severity` against 0.5.0 — the stability contract holds. No codes added, removed, or re-graded.

### Changed — catalog

- `SEC-B4D missing-data-subject-rights-path`, `SEC-C4C audit-trail-not-durable-destroyed-by-deletion`, `ARC-C1F generated-artifact-drift-unverified-in-build` — the three codes added at 0.5.0 — now carry `criteria` (qualification plus nearest-neighbour exclusion, the bar the 0.4.0 additions set) and reciprocal `see_also`.
- Their neighbours gain the reciprocal side and, where they had none, a `criteria` that names the boundary: `SEC-B4B excessive-data-collection` ↔ `SEC-B4C missing-retention-limit` ↔ `SEC-B4D` (over-collection at intake / retention window / subject-rights path); `SEC-C4B missing-audit-logging-for-sensitive-action` ↔ `SEC-C4C` (no record written / record written then destroyed); `ARC-C1B ci-trigger-path-filter-incomplete` ↔ `ARC-C1F` (check exists but is path-filtered out / no regeneration check at all).
- `DAT-C1B n-plus-one-query` `notes` no longer cites `QAL-G1D` as if it were live; that draft code did not survive the 0.2.0 identity-base reset.

### Changed — governance docs (#31)

- **Entry-point cadence pinned.** The roster changes — admission *and* absorption — only at the even-minor entry points **0.0.0 / 0.2.0 / 0.4.0 / 0.6.0 / 0.8.0**; docs previously said 0.4.0 / 0.6.0 / 0.8.0 and framed it as admission-only. After 1.0 any roster change (add, absorb, rename, remove) is a **major** release. The MOC/CMP absorption at 0.5.0 is recorded as the one off-cadence roster change, made before this rule was pinned.
- **FRN / LGL corrected to *proposed*.** The 0.4.1 entry below and the lifecycle docs called them *provisional* — a stage the ladder defines as already admitted — while 0.6.0, their admission point, has not shipped. They are proposed for admission at 0.6.0 and not yet on the ladder; the *provisional* rung is currently empty. The 0.4.1 text is preserved as written.
- `CONTRIBUTING.md` no longer describes MOC/CMP as draft candidates (absorbed at 0.5.0).
- The grammar example `SEC-A2D` (README, SCHEMA, CHARTER, CONTRIBUTING) never existed; it is now the real `SEC-A1A`, whose data the SCHEMA example already carried. `superseded_by` / `see_also` examples likewise point at real codes.
- `domains/*.yml` header comments say `PRE-1.0` instead of the retired `INCUBATING`.

Stability contract checked against `build/ocrdb-0.5.0.json`: all 395 codes byte-identical on `name`/`default_severity`.

## [0.5.0] - 2026-08-25

Round-2 calibration **absorbed** the two draft candidate domains — **MOC (model-as-code) → ARC** and **CMP (compliance/governance) → SEC**. Round-2 measured that their findings overwhelmingly file into an existing approved domain (homelessness 2.6% / 9.7% against a 50% floor) — a distinct *home*, not a distinct *domain* — so neither advanced to approved. Both are re-proposable at the 0.6.0 / 0.8.0 entry points. The corpus surfaced three genuinely-new gaps no existing code covered, added here. **392 → 395 codes.**

### Added — catalog (3 codes from the MOC/CMP absorb)

- `ARC-C1F generated-artifact-drift-unverified-in-build` (MEDIUM) — a committed generated artifact (e.g. `engine_traits.json`, `servicelist.go`, an OpenAPI spec) with no CI/build step that regenerates it and fails on a diff against its generator source, so a stale artifact ships silently. The MOC core: reviewers hit the identical hazard on 9 targets and scattered it across six existing codes, proving no canonical home.
- `SEC-B4D missing-data-subject-rights-path` (LOW) — the data model holds a subject's personal data but exposes no self-service access / portability / erasure path (GDPR Art. 15/17/20). Distinct from `SEC-B4B` (over-collection) and `SEC-B4C` (retention).
- `SEC-C4C audit-trail-not-durable-destroyed-by-deletion` (MEDIUM) — audit records destroyed through the same channel they audit (a CASCADE wipes a user's trail on account deletion; a bulk-delete purges history), with no append-only / tamper protection. Distinct from `SEC-C4B` (missing-audit-logging): the log *is* written, then destroyed.

### Changed — catalog

- `SEC-B4C missing-retention-limit` `criteria` widened to cover a retention window that is ABSENT **or** present-but-unconfigurable (a hardcoded / compile-time constant with no config key) — both leave the operator unable to bound retention. `name` / `default_severity` unchanged.

### Domain roster

- **MOC and CMP absorbed** (draft → absorbed): MOC → ARC, CMP → SEC. The roster stays at **10 approved** domains; standing candidates are now provisional **FRN / LGL** only. Recorded in `RATIFICATION.md`, `CHARTER.md`, `SCHEMA.md`.

## [0.4.1] - 2026-08-22

Patch release: a severity-grading refinement to one code's `criteria`, plus the domain-lifecycle vocabulary formalization. All 392 codes stay byte-identical on `name`/`default_severity` against 0.4.0 — the stability contract holds.

### Changed — catalog

- `AGT-B1A incomplete-mediation-coverage-gap` `criteria` now grade severity by the **capability of the ungated invocation class**: HIGH when that class can write, execute, or exfiltrate (an ungated Bash/Edit/Write, or any path to un-adjudicated egress); MEDIUM when the ungated class is read-only and its output is adjudicated — e.g. a review scope-fence constraining Read/Grep/Glob only, with no write/exec/egress channel — especially where the gap is disclosed. A read-only, adjudicated, disclosed coverage gap is defense-in-depth, not a directly-exploitable HIGH. `name`/`default_severity` unchanged (the default stays HIGH — the write/exec anchor case).

### Terminology — domain-lifecycle vocabulary formalized

The domain-status vocabulary is unified to the four-stage ladder **provisional → draft → approved → ratified**, now defined canonically in `RATIFICATION.md`. Earlier docs used "active / incubating / ratified" loosely — "incubating" for the whole pre-1.0 catalog, "active" for both the core roster and the per-code `status` flag, and "ratified" for the 0.1 seeding session. Those are now unified:

- The 10 core domains (SEC, COD, ARC, TST, QAL, AGT, DAT, OPS, ACC, LNG) are **approved**; the candidate domains MOC, CMP are **draft** and FRN, LGL are **provisional**.
- **No domain is ratified until 1.0** — the one-time roster-and-code stability freeze. The legacy "incubating" framing (the whole catalog being pre-1.0) is retired in favor of this precise statement.
- Domain **stage** is now described as a **derived** property rolled up from the live catalog (derivation rule to be finalized) — distinct from, and never conflated with, the per-code `status: active | deprecated` field.
- The version history was reconstructed to match the ladder, and the roster-freeze point is corrected from the previously-documented **0.5.0** to **1.0**, with candidate-domain entry points at **0.4.0 / 0.6.0 / 0.8.0**.

This is a **terminology refinement**, not a change to what was done or to any shipped catalog data: no code, `name`, `default_severity`, `status`, or entry was added, removed, or re-graded; `domains/*.yml` data and the build tooling are untouched. Prior release entries below are preserved as-is and retain their original wording. `CHARTER.md`, `SCHEMA.md`, `README.md`, and the domain-file headers now defer to `RATIFICATION.md` for the canonical ladder.

## [0.4.0] - 2026-08-18

First evidence-graded additions from a ground-truth corpus. Introduces the `proof-backed` provenance value — a finding observed against [BursarBuddy](https://github.com/psyberone/bursarbuddy), a deliberately-vulnerable app where each entry is a *planted* vulnerability with a *passing executable exploit proof*. Distinct from `corpus` (observed in real repos) and `prior-art` (a cited standard): the hazard is proven reachable. `proof-backed` entries are **proof-required** — the validator rejects one that does not carry the proof as an example. **390 → 392 codes.**

### Added
- `SEC-C1F missing-object-level-authorization` (HIGH, CWE-639/566) — object-level authorization (OWASP API1, BOLA/IDOR), the gap the catalog's *function*-level `SEC-C1C` (API5, CWE-862/285) did not cover. The two are now reciprocal `see_also` and their `criteria` split the boundary: a per-record ownership check vs a route/function guard. Proof: BursarBuddy BB-0002.
- `SEC-C2C user-enumeration-via-response-discrepancy` (MEDIUM, CWE-203/204/205) — an observable response oracle (status code, message, or timing) that classifies whether an identifier exists, independent of brute-force protection (`SEC-C2A`). Proofs: BursarBuddy BB-0003 (login) and BB-0004 (signup).
- Provenance value `proof-backed`, plus a validator rule requiring `proof-backed` entries to carry a proof example.

### Changed
- `LNG` area B renamed `plural-format` → `locale-formatting` (incubating pre-1.0 refinement — the area covers locale-aware formatting beyond pluralization). No code or entry-name changes.

Stability contract checked against `build/ocrdb-0.3.1.json`: the 390 prior codes stay byte-identical on `name`/`default_severity`.

## [0.3.1] - 2026-08-14

Criteria pass on the three domains seeded in 0.3.0. Adds a `criteria` disambiguation block — positive qualification plus nearest-neighbor exclusion, in the 0.2.x boundary-consolidation style — to the 18 `OPS`/`ACC`/`LNG` codes that lacked one, so **all 25 seeded codes now carry `criteria`**. No new codes, no renames, no severity re-grades: the 390 codes stay byte-identical on `name`/`default_severity` (stability contract checked against `build/ocrdb-0.3.0.json`, passed clean). This is the first release **built on the 4.x-hardened tooling** — atomic artifact writes, duplicate-key + display-field validation, and script-safe catalog HTML — so the shipped build reflects the corrected build/validate path.

### Changed
- `OPS`/`ACC`/`LNG` — `criteria` added to the 18 codes that lacked it (OPS-A1B, OPS-B1B, OPS-C1A, OPS-C1B, OPS-D1B; ACC-A1B, ACC-B1B, ACC-C1A, ACC-D1A, ACC-E1A, ACC-F1A; LNG-A1B, LNG-B1A, LNG-B1B, LNG-C1A, LNG-D1A, LNG-E1A, LNG-F1A), each citing the governing standard (WCAG SC / 12-Factor / SRE / i18n / Unicode) and excluding its nearest neighbor by code.

## [0.3.0] - 2026-08-14

Seeds and activates the three domains `CHARTER.md` had declared incubating since 0.1: `OPS` production-readiness, `ACC` accessibility, `LNG` language/internationalization. Source grows **365 → 390 codes (25 additions)**, all in the three new domains; no renames, no severity re-grades, no removals — the 365 pre-existing codes are byte-identical on `name`/`default_severity`. The 0.2.0 release bundle stays the frozen stability anchor; this release's stability contract was checked against 0.2.1 (`build_bundle.py --baseline build/ocrdb-0.2.1.json`) and passed clean.

### Added
- `OPS` production-readiness — 9 codes across 5 areas (external-call resilience, lifecycle/shutdown, deployment-config, resource-limits, observability): missing-timeout-on-external-call, retry-without-backoff-or-jitter, no-graceful-shutdown-drain, fake-or-noop-health-check, unvalidated-startup-configuration, unconditional-startup-side-effect, unbounded-resource-consumption, missing-pagination-or-result-cap, silent-failure-without-telemetry.
- `ACC` accessibility — 8 codes across 6 areas (semantics, keyboard, forms, live-regions, contrast, motion), WCAG-crosswalked: icon-only-control-missing-accessible-name, non-text-content-missing-alternative, non-interactive-element-used-as-control, focus-indicator-suppressed, input-missing-programmatic-label, dynamic-status-not-announced, info-conveyed-by-color-alone, motion-ignores-reduced-motion-preference.
- `LNG` language/internationalization — 8 codes across 6 areas (externalization, plural/format, grammar, key-drift, encoding, directionality): hardcoded-user-facing-string, string-assembled-outside-i18n, locale-unaware-number-date-format, naive-pluralization, translation-assembled-by-concatenation, translation-key-drift-or-missing-fallback, byte-vs-codepoint-length-confusion (`CWE-176`), missing-rtl-bidi-support.
- `SCHEMA.md` active domain set grows to **10** (`OPS`/`ACC`/`LNG` move out of "incubating, declared not yet seeded"); a new **"Domain routing for overlapping hazards"** section adds cross-domain tiebreakers: `OPS`↔`SEC` (externally/maliciously triggered failure → SEC; internal/systemic/self-inflicted → OPS), `OPS`↔`ARC` (deliberate architectural fail-open decision → ARC; runtime operational error-swallowing → OPS), `ACC` exclusive ownership of user-facing assistive-technology defects (never QAL), and `LNG`↔`DAT` (locale-aware formatting of user-facing UI text → LNG; raw data-layer encoding stays DAT).
- `CHARTER.md` updated to the 10-domain active roster; the old "Incubating (declared, not yet seeded)" clause for `OPS`/`ACC`/`LNG` is retired.
- Reciprocal cross-domain `see_also`: `OPS-A1A` ↔ `SEC-F2A` (systemic/self-inflicted timeout stall vs. externally-triggered) and `OPS-E1A` ↔ `COD-B2C` (runtime error-swallow-without-telemetry vs. the generic wrong-result home), per the new routing note.

### Deferred (→ 0.3.1)
- A `criteria` pass (positive-qualification + nearest-neighbor exclusion, per the 0.2.x boundary-consolidation style) across the newly seeded domains — only 7 of the 25 new codes carry `criteria` today; the rest currently lean on the SCHEMA routing note alone for disambiguation.
- Two candidate cross-domain `see_also` edges surfaced in planning were dropped rather than inventing a counterpart code: `ACC-A1A` has no QAL near-neighbor (QAL area F is code-convention consistency, not UI/accessibility regression), and `LNG-E1A` has no `DAT` near-neighbor (`domains/dat.yml` has no text-encoding code; its "serialization" entries are DB/ORM query serialization). Revisit if either domain gains a matching code.

## [0.2.1] - 2026-08-13

Accumulated 0.2.x refinement since 0.2.0: catalog self-consistency (Tier 0), DAT durable-file expansion (Tier 2), consumer-side disposition vocabularies (Tier 3), and boundary/criteria consolidation. Source grows 357→365 codes (8 additions, all in the Tier 2 DAT expansion); no renames, no severity re-grades. The 0.2.0 release bundle stays the frozen stability anchor.

### Changed
- Corrected the domain-file banners from the false "0.1 (RATIFIED; codes final at the 0.1 tag)" to an accurate incubating header.
- `SCHEMA.md` domain seed now lists all seven active domains (added `AGT`, `DAT`) and the incubating `OPS`/`ACC`/`LNG`.
- Promoted the R2 severity-grading rubric into `SCHEMA.md` (was only in `RATIFICATION.md`).
- Renamed the two incubating domains whose codes exceeded the three-letter domain grammar to `ACC` (accessibility) and `LNG` (language/internationalization).
- Criteria consolidation (pre-0.3.0): sharpened boundaries + reciprocal see_also across the doc-vs-code drift cluster (ARC-G/D3, QAL-C) and added a normative 'Domain routing for overlapping hazards' rule to SCHEMA.
- Sharpened the error-swallowing boundaries (SEC-F1B=security-relevant / ARC-F2G=overbroad-catch / COD-B2C=generic wrong-result home) with reciprocal see_also.
- Sharpened the assertion-efficacy family (TST-B2A/B1C/B1A/B1E, TST-G3F as residual) with grade-by-consequence criteria + reciprocal see_also.
- Sharpened the duplication/complexity boundary — ARC-A3A vs QAL-D1A (new-module-edge rule) and ARC-A1C (separable concerns) vs QAL-H1A (single-concern complexity) with reciprocal see_also.
- Added the AGT-A1A vs AGT-A1B tiebreaker — demonstrated-injection vs exposure, with an evidentiary bar and mitigation handling — plus reciprocal see_also.
- Sharpened the doc-vs-code drift boundary: reframed ARC-D3B as a documentation-vs-repository structural disagreement (routing note's ARC bullet extended to doc-vs-repo-reality; inert-staleness clarified as pointer drift) with a reciprocal ARC-D3B↔QAL-C1C cross-reference, and aligned SEC-F1B's examples with its security-relevant-only criteria.

### Added
- Two consumer-side finding-field vocabularies in SCHEMA + `tools/validate.py` — `severity_modifier` reasons (×8) and `disposition` (×4: defect/control-present/not-applicable/correct-substrate) — so instance-level severity context and the present-but-defended / correct-substrate cases have shared terms. Not enforced on catalog entries (consumer fields); clarified that `character` is entry-level and `disposition` instance-level.
- `migrations/0.1.0-to-0.2.0.md` — the committed source-of-record for the 0.1→0.2 clean-rewrite folds (previously an untracked working note), so `build/ocrdb-0.2.0-migration.json` is reproducible in any checkout.
- `build/ocrdb-0.2.0-migration.json` — machine-readable record of the 24 codes folded in the 0.1→0.2 rewrite (generated by `tools/build_migration.py`, cross-checked against the release bundle diff).
- DAT area F (durable-file-and-local-state) — 5 codes for non-RDBMS persistence (non-atomic/lost-update/destructive-rewrite file writes, unversioned format, unbounded read); plus DAT-B1E/B1F migration-safety and DAT-E1D mirror-source-divergence. Corpus-grounded from the 2026-08-11 calibration panel.
- `tools/validate.py` now enforces the prior-art budget (≤25% ungrounded-prior-art per domain) — a warning pre-1.0, a hard error at 1.0; SCHEMA wording made precise.

## 0.2.0 — 2026-08-11 (clean identity base, breaking)

A sanctioned **pre-1.0 identity-base reset**. The 0.1 release had duplicate
codes for the same hazard, dead-letter promises (`see_also` declared but never
populated), and vendor names leaked into a public taxonomy. This release fixes
all three. Per the stability contract, codes are held stable *per release* but
free to change *before* 1.0 (CHARTER, SCHEMA.md) — there are no 0.1.0
consumers yet, so the 0.1 pin promise protected no one. **381 → 357 entries**
(24 duplicate codes removed).

**Single-homing (identity):** 19 advisor-verified same-hazard clusters plus
the `TST-G3C` verbatim duplicate resolved by **clean rewrite**: each
duplicate's YAML block is deleted outright and folded into its named
survivor (distinct `examples`/`cwe`/`recurrence` merged; severity set by
the R2 bar — "exploitable now, data loss, or silently wrong at scale"). Four
of these clusters fold two duplicates into one survivor each, so the 20
cluster-groups remove **24 codes** in total. **No `status: deprecated`
tombstones** — this is a rewrite, not a deprecation. `COD-E2B` was flagged as
a same-hazard candidate but **kept and re-scoped** (its production example is
genuine, not a duplicate). Full working notes, severity-reconciliation flags,
and the CWE/recurrence fold policy live in `scratch/0.2-migration.md`
(git-ignored, not shipped); the migration table below is the shareable
summary:

| Removed code | Survivor |
|---|---|
| `COD-D2A` | `ARC-D3A` |
| `SEC-G3A` | `QAL-C1C` |
| `ARC-D3C` | `QAL-C1C` |
| `QAL-A2A` | `ARC-E1A` |
| `ARC-B1B` | `QAL-C1D` |
| `ARC-G3A` | `TST-E1B` |
| `ARC-A4B` | `QAL-E2B` |
| `QAL-D2A` | `TST-G1A` |
| `QAL-D2B` | `TST-G1B` |
| `QAL-E2A` | `TST-C3D` |
| `TST-G2B` | `TST-D2A` |
| `QAL-A1A` | `TST-C3C` |
| `ARC-A2E` | `TST-C3C` |
| `TST-G2C` | `TST-C4B` |
| `QAL-F3A` | `TST-C4B` |
| `TST-G1D` | `TST-C2A` |
| `QAL-F2C` | `TST-C2A` |
| `ARC-F2F` | `AGT-C1A` |
| `COD-B1B` | `ARC-F2C` |
| `SEC-G1A` | `COD-C1A` / `COD-C1B` (split fold) |
| `ARC-E3D` | `COD-C3B` |
| `SEC-C4A` | `SEC-C4B` |
| `COD-A1B` | `COD-F1B` |
| `TST-G3C` | `TST-C1A` |

Per-domain: `ARC` 77→70, `COD` 58→55, `QAL` 58→51, `SEC` 73→70, `TST` 80→76,
`AGT` 16 (unchanged), `DAT` 19 (unchanged).

**Disambiguation:** `criteria` (positive-qualification rule + nearest-neighbor
exclusion, naming the neighbor code in prose) added to 44 entries across the
audit's 9 confusable-boundary clusters plus the top Appendix-B priority pairs
(SEC's four high-priority pairs, the AGT-B1 authority-scope cluster, the
DAT-B1 destructive/irreversible/non-idempotent triangle, and `TST-C2B` vs
`TST-G1B`, the one surviving-pair boundary an independent advisor re-check
flagged post-rewrite). `see_also` — declared in 0.1 but never populated —
is now populated with mutual cross-references across 56 entries (48 pairs): the routing hints 0.1
promised but never delivered.

**Provenance:** normalized to a vendor-neutral controlled vocabulary of 7
active tiers — `corpus`, `tool-observed`, `gap-review`, `prior-art`,
`owasp-align`, `asvs-align`, `openssf-align` (an 8th, `cwe-align`, is defined
in the vocabulary and reserved for future crosswalk-driven additions, not yet
assigned to any entry). Commercial tool names (`coderabbit`, `copilot`),
internal run/skill identifiers (`pr945`, `skills-class`, `simplify-skill`,
`code-simplifier-agent`, `receiving-code-review-skill`), version-qualified
corpus tags (`corpus-4x`, `corpus-2.3.0`), and source-specific gap-review tags
(`deep-gap-review`, `gemini-gap-review`) are stripped — OSS project names and
named standards are retained. **Examples:** 48 examples across 27 entries
(AGT/ARC/COD/SEC), truncated at 0.1's ~110-char signature bug, repaired: 13
completed unambiguously, 35 trimmed to the last complete clause.

**Validator hardening (`tools/validate.py`):** four checks added —
`see_also`-target existence (a `see_also` pointing at a nonexistent code is
now a hard error), duplicate-domain declaration, `automated_by` shape
(`tool:rule-id` pattern), and provenance-controlled-vocabulary membership.

**Schema (breaking):** field `typical_severity` → `default_severity`. Freezes
at 1.0 per the governance change below.

**Governance:** the stability freeze is now stated as activating at **1.0**,
not at each 0.x tag (CHARTER.md, SCHEMA.md) — 0.x releases are held stable as
a courtesy, not a contract, which is what licenses this release to change
codes at all. A `CHARTER.md` concurrency-domain drift (`COD-G` in the
single-homing prose vs the ratified `COD-F`) was fixed. The 0.1.0 changelog
entry's false "+ `see_also` cross-refs" credit — `see_also` was declared in
0.1 but never actually populated — was removed retroactively.

**Gate A (domain-unpinned re-run):** with duplicates removed and `criteria`
present, a 100-finding recurrence-weighted, domain-stratified re-run measured
**85% full-code / 86% category** 3-way advisor agreement (89% / 90%
pairwise), **zero duplicate-driven splits** (the "same hazard under two
codes" wobble that drove 0.1's residual disagreement is gone) and **zero
hallucinated codes** across 300 assignments, on the harder unpinned task (full
357-code menu, not a pinned domain). Below the pinned 0.1 baseline (91% / 94%)
by construction — unpinned assignment is a harder task — but validates the
single-homing rewrite. Full method, per-domain breakdown, and the 15
remaining near-boundary disagreements (mostly ARC/COD/QAL contract-drift; DAT
uncovered, its examples having been re-homed in Task 3-4): see
`reviews/2026-08-11-gate-a-unpinned.md`.

## 0.1.0 — 2026-08-10 (first ratified release, private incubation)

The seeding round: 320 mined draft entries walked in an owner ratification session, restructured per the rulings below, and re-lettered by typical severity into final codes. **381 entries across 7 domains.** Codes are held stable per release but may change before 1.0 (incubating).

**Domains:** `SEC` security (73), `COD` correctness (58), `ARC` architecture (77), `TST` testing (80), `QAL` quality/maintainability (58), **`AGT` agentic-trust (16, new)**, **`DAT` data-and-persistence (19, new)**. Declared incubating (no codes yet): `OPS`, `ACC`, `LNG`.

**Ratification rulings applied:**
- **Single-homing (big rock #0):** verified cross-domain duplicates collapsed to one home each. Adversary-exploitable `COD-E1*` dissolved into `SEC`; thread-safety unified into the new `COD-F`; resource leaks single-homed in `COD` (test-code leak survives distinctly in `TST`).
- **`AGT` promoted** from `SEC-G` to its own domain (prompt-injection, tool/permission scoping, output-trust, autonomy/oversight, cost-safety, data-egress) — includes two corpus incidents `SEC` couldn't express (agent-confabulated-action, secret-materialized-into-agent-output).
- **`DAT` domain added** — the `database` review panel finally has a vocabulary (schema, migrations, query-patterns, transactions, data-lifecycle); `n-plus-one` moved here from `QAL`.
- **`ARC-H` test-suite-architecture migrated into `TST`** as area G.
- **`COD-F` concurrency + `COD-G` data-representation-and-time** added (corpus-blind territories).
- **Gap entries adopted** (crosswalk-backed, ~19% prior-art, under the 25% ceiling): `SEC-I` web-session-and-browser-boundary (CSRF/session/JWT/CORS/ReDoS), `SEC` privacy category (PII-in-logs), weak-standard-crypto, abandoned-dependency, `QAL-I` observability, `TST` flakiness (unseeded-randomness, wall-clock, test-order-coupling).
- **`character: defect|opportunity`** field adopted (absent = defect; dead-code = defect). **`automated_by`** field adopted (linter-rule mapping → consumer skip-rule). **`see_also`** cross-reference field adopted.
- **Severity calibration:** `missing-referenced-file` and `hardcoded-absolute-path-in-source` re-graded CRITICAL → HIGH (single-incident inflation, not universal-CRITICAL).

**License (decided 2026-08-10):** CC BY-SA 4.0 (content) + MIT (tools) — see LICENSE. Post-ratification: re-run Gate A domain-unpinned now that single-homing is resolved (measures cross-domain assignment stability the pinned eval couldn't).
