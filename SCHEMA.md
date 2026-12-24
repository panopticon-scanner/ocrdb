# OCRDb Schema — Normative

**Status:** Normative — pre-1.0. No domain is ratified until 1.0; the stability contract below **activates at the 1.0 release**; until then, codes may be renamed, split, merged, and re-lettered freely. Domain lifecycle stages (provisional → draft → approved → ratified) are defined canonically in `RATIFICATION.md`.

## Code grammar

```
DOMAIN (3 letters) - AREA (letter) CATEGORY (digit) ISSUE (letter)
SEC-A1A
```

- **Domain** — 3-letter, tool-neutral. Active set: the 10 **approved** core domains — `SEC` security, `COD` correctness, `ARC` architecture, `TST` testing, `QAL` quality/maintainability, `AGT` agentic, `DAT` data, `OPS` production-readiness, `ACC` accessibility, `LNG` language/internationalization. The roster changes only at the even-minor entry points 0.0.0 / 0.2.0 / 0.4.0 / 0.6.0 / 0.8.0 (`MOC`/`CMP` entered 0.4.0 as draft and were absorbed into ARC/SEC at 0.5.0 — the one off-cadence change; `FRN`/`LGL` were admitted at 0.6.0. FRN was absorbed into COD at 0.6.0 after round 2. LGL is a calibration skeleton that holds at provisional, outside the active set) and freezes once at 1.0 — see the domain-lifecycle ladder in `RATIFICATION.md`.
- **Area** — a letter (`A`–`Z`) naming a coherent territory within the domain.
- **Category** — a digit (`1`–`9`) within the area.
- **Issue** — a letter naming a **distinct defect type** (not a severity slot). At seeding time, issue letters within a category are assigned in typical-severity order (a mnemonic aid only — the letter's meaning never changes even if severities are later re-graded).
- **Versioned citation form** (outside a pinned context): `ocrdb-v0.5-SEC-A1A`.
- **Domain fallback code**: `<DOM>-X0X` — used by consumers when no specific issue fits. It is a **reserved non-entry form** that deliberately sits OUTSIDE the entry grammar above (`0` is a reserved category digit, `X` a reserved area/issue letter), so a real entry code and the sentinel can never collide. Fallback usage is the catalog-gap signal that feeds curation; `X0X` is never assigned to a real entry. Every declared domain has a fallback, e.g. `SEC-X0X`, `OPS-X0X`.

## Entry schema

Each domain lives in `domains/<dom>.yml`:

```yaml
domain: SEC
name: security
guide: "…"                   # helper text for agents choosing a code — broad, points lower (0.7.0)
areas:                       # hierarchy naming, plus helper text at each level
  A:
    name: injection-and-unsafe-execution
    guide: "…"               # what belongs in this area; points at its categories
    categories:
      1: command-execution
    category_guides:         # per category: points at its codes, names the easy confusions
      1: "…"
entries:                     # one entry per issue code
  SEC-A1A:
    # ---- required core ----
    name: os-command-injection        # kebab-case, stable once released
    default_severity: HIGH            # INFO | LOW | MEDIUM | HIGH | CRITICAL
    status: active                    # active | deprecated
    provenance: [corpus]              # where this entry came from — see "Provenance vocabulary" below
    # ---- optional enrichment (any subset, added when needed) ----
    recurrence: 17                    # corpus recurrence count at seeding (importance weight)
    character: defect                 # defect | opportunity (absent = defect)
    definition: "…"                   # one paragraph
    criteria: "qualifies when …; elevate if …"
    superseded_by: SEC-A1B            # required iff status: deprecated (illustrative here — SEC-A1A is active)
    cwe: [CWE-78]
    iso5055_measure: [security]
    iso25010: [security.integrity]
    odc: {type: checking, trigger: logic-flow}
    owasp: {top10_2025: A03, asvs: [v5.0.0-3.2.1]}   # agentic_2026: [ASI01] on AGT codes — see "`owasp`"
    cert_rule: []
    sonar_rule: []                    # S-ids; mapping only, no content reuse
    codeql: {tags: [security/cwe/cwe-078]}
    semgrep: {category: security}
    mantyla_class: functional         # functional | evolvability
    automated_by: [ruff:E401]         # linter/formatter rule that catches it mechanically;
                                      #   absent/empty = requires human/agent judgment
    see_also: [COD-A1A]               # cross-references to the single home of a related hazard
    severity_range:                   # permitted per-instance grades (0.7.0) — see "Severity range"
      floor: MEDIUM
      ceiling: CRITICAL
      raise_when: [{to: CRITICAL, condition: "…observable fact about the instance…"}]
      lower_when: [{to: MEDIUM, condition: "…"}]
    examples: ["…"]                   # illustrative finding titles (bad), and/or {bad: …, good: …}
    remediation: "…"
    notes: "…"                        # curation notes, contested classifications
```

### `automated_by` (0.1)

Names the linter/formatter rule that would catch the issue mechanically (e.g. `ruff:E401` for combined-imports). A consumer whose deterministic tool scan ran can instruct reviewers to SKIP `automated_by` entries and disclose the suppression class — the taxonomy encodes *why* a machine-catchable finding is absent, so reviewer-model budget isn't spent re-finding free lints. Empty/absent means the issue needs judgment.

### `see_also` (0.1)

Cross-references the single home of a related hazard (per the single-homing rule in the charter). A `COD` leak entry may `see_also` the `TST` test-code-leak variant; a domain that declines a hazard points at the domain that owns it. `see_also` never creates a second identity for the same hazard — it is a pointer, not a duplicate.

### `iso5055_measure`

The ISO/IEC 5055 quality characteristics a code falls under: a list drawn from `security`, `reliability`, `performance-efficiency` and `maintainability`, in that order.

It is **derived, never authored**. A code carries a measure when one of its `cwe` IDs appears, by exact ID, in that measure's list in `tools/iso5055_cisq.json`. That file is CISQ's published list of the ISO 5055 measures (<https://www.it-cisq.org/coding-rules/>, "Copyright © 2022, Object Management Group, Inc.", read 2026-12-24): each measure's parent weaknesses with their contributing children, which the page describes as "possible instantiations of the parent weakness and should also be mitigated in the code". There is no walk up or down the CWE tree beyond that list. MITRE CWE view 1305 ("CISQ Quality Measures (2020)") is kept in the file as a cross-check: every parent it lists is in CISQ's list, which adds CWE-833, CWE-917, CWE-1057 and CWE-1121.

- `tools/validate.py` checks the field both ways: a code whose `cwe` derives a measure must carry exactly that list, and a code may not carry a measure its `cwe` does not derive. The two fields cannot drift.
- The list has not been checked against the ISO/IEC 5055 text itself, which is not freely available. The measure is a characteristic-level label. It is not a claim that a code, or code it is found in, conforms to ISO/IEC 5055.

### `wcag`

A list of WCAG success criteria the code's defect fails, cited by number: `"<principle>.<guideline>.<criterion>"`, e.g. `["4.1.2"]`. Source: *Web Content Accessibility Guidelines (WCAG) 2.2*, W3C Recommendation, 12 December 2024 (<https://www.w3.org/TR/2024/REC-WCAG22-20241212/>). Used on ACC codes.

A code lists only the criteria its own text says the defect fails, each checked by number and title against the Recommendation. A criterion the text names as a neighbour or exclusion ("… is not this code") is not listed. `tools/validate.py` checks the form and refuses a repeat. The numbers are strings, so YAML cannot read them as anything else.

### `owasp`

A crosswalk to OWASP projects, one key per project edition, so an ID never has to be read against the
wrong numbering. Every key is optional; a code with no match has no key, never an empty list.

- `top10_2025` — one OWASP Top 10:2025 category, `A01`–`A10`.
- `asvs` — a list of OWASP ASVS requirements, each cited with its ASVS version: `v<version>-<chapter>.<section>.<requirement>`, e.g. `v5.0.0-1.2.5` (the form ASVS itself recommends, "How to Reference ASVS Requirements"). Source: *OWASP Application Security Verification Standard 5.0.0* (May 2025, CC BY-SA 4.0). A requirement is listed only when its text verifies exactly the control whose absence is this defect. A code that names several cases lists one requirement per case it covers, and a case with no exact requirement leaves only that case uncovered. A heuristic code maps like its demonstrated form.
- `agentic_2026` — a list of entries from the *OWASP Top 10 for Agentic Applications for 2026* (OWASP GenAI Security Project, "Version 2026", December 2025, CC BY-SA 4.0), `ASI01`–`ASI10`. Used on AGT codes. A code lists the entry whose description or "Common Examples of the Vulnerability" names this defect; a code that would need a stretch to fit is left unmapped.

A crosswalk names the risk a weakness belongs to. It is not a claim that an instance exploits it, the same reading `cwe` has: an exposure precursor such as AGT-A1B maps to the same entry as its demonstrated form. `tools/validate.py` refuses an unknown key, an ID outside its edition's form, an empty list, and a repeated ID.

### Guides (0.7.0)

`guide` (domain and area) and `category_guides` (per category, keyed like `categories`) are short helper texts for review agents choosing a code. They read top-down: the domain guide says what the domain covers, when to choose it over its nearest neighbouring domains, and which areas to look in; an area guide names what belongs there and points at its categories; a category guide points at its codes and names the ones that are easy to confuse. A guide **routes, it never redefines**: where it and an entry's `criteria` disagree, the criteria win.

### `severity_range` (0.7.0)

The grades an instance of this type may carry, and the observable conditions that move it off `default_severity`:

- `floor <= default_severity <= ceiling`.
- Every `raise_when` rung `{to, condition}` lands above the default and at most at the ceiling. Every `lower_when` rung lands below the default and at least at the floor.
- A ceiling above the default needs a rung that reaches it, and so does a floor below it. **A grade with no rung is not permitted.** That is the point of the field: a reviewer may not promote an instance above the default without the explicit carve-out that names when.
- A `condition` is an observable fact about the instance, such as "reachable from an unauthenticated request" or "the lost data has no other copy". It is never "if severe". A raise to HIGH or CRITICAL must meet the grading bar (see *Severity scale*).
- `lower_when` rungs are code-specific. The generic per-instance reasons stay in the *Severity-modifier vocabulary* and apply catalog-wide; rungs do not restate them.
- `tools/validate.py` enforces all of the above. The field is optional while the catalog is pre-1.0; every 0.7.0 entry carries one.

### `character` (from the agentic-skills survey)

The same underlying pattern (duplication, dead code, missing abstraction) is classified as a **defect** by one emitting source and an **opportunity** by another, depending on where in the lifecycle it is caught. `character` carries that distinction on a single issue type without forking the taxonomy:

- `defect` (default when absent) — the entry names something wrong.
- `opportunity` — the entry names an improvement a reviewer/skill may propose; instance severity still applies, but consumers may route these to a different workflow (refactor queue vs. fix queue).

Emitting skills default to `character: opportunity` unless explicitly running in a defect-hunting mode. Where sources disagree (e.g. dead code: YAGNI-defect vs. refactor-opportunity), the entry's `notes` records the contest and ratification picks the default.

`character` is an **entry-level** default (the finding-*type*'s nature); it is distinct from a finding's **instance-level** `disposition` (see *Finding disposition vocabulary*), which a consumer sets per finding. A `character: defect` type can still have a `disposition: control-present` instance.

## Severity scale

`INFO < LOW < MEDIUM < HIGH < CRITICAL`. `default_severity` is the *typical* grade for the defect type — never a per-instance verdict. Consumers may override per instance under their own disclosed discipline (panopticon: `severity_override {from, to, reason}`, advisor-checked). Trend lines anchor to the catalog default so overrides never bend history.

**Normative grading rule (R2 bar):** grade `default_severity` against a single bar — *exploitable now, data loss, silently wrong results at scale, or a user blocked from completing a task* (0.7.0: an accessibility or usability barrier that stops a user group — screen-reader, keyboard-only, low-vision — from progressing at all is HIGH+, not "real but below the bar"). CRITICAL/HIGH are reserved for hazards meeting the bar; a hazard that is real but does not (dead config, style/metadata drift, hygiene) grades MEDIUM or below. Severity is a property of the defect type, never the instance.

## Stability contract (activates at 1.0)

Per CWE discipline:

1. **Codes are immutable from the 1.0 release** — never reused, renamed, or re-lettered thereafter. Before 1.0 the catalog is pre-1.0 and codes may change (per CHARTER); 0.x releases are held stable as a courtesy, not a contract.
2. Corrections happen by `status: deprecated` + `superseded_by` + a new code.
3. Releases are semver'd with changelogs; consumers pin a release (`build/ocrdb-<ver>.json`).
4. `tools/validate.py` enforces this mechanically against the previous release bundle: a code that disappears or changes `name` fails the build.

## Two axes — domain stage vs. code status

OCRDb tracks two independent maturity properties; do not conflate them.

- **Code status** — the per-entry `status: active | deprecated` field above. It is the inclusion / stability flag the build reads: `tools/build_bundle.py` filters on `status == "active"`, and `superseded_by` is required when `status: deprecated`. It is a property of a single **code**.
- **Domain stage** — `provisional | draft | approved | ratified`, a property of a whole **domain**. It is **derived** (rolled up from the live catalog), not a stored field: there is no `stage:` or `maturity:` key in the YAML, and the roll-up **derivation rule is to be finalized**. The 10 domains in the active set above are **approved**; provisional and draft candidates are calibration skeletons outside `domains/*.yml`; `ratified` is the 1.0 stability-locked state — **no domain is ratified pre-1.0**.

The four-stage ladder, the version history, the promotion gates, and the 0.0.0 / 0.2.0 / 0.4.0 / 0.6.0 / 0.8.0 entry-point cadence are defined canonically in `RATIFICATION.md`; this schema documents only the per-code `status` field and the fact that domain `stage` is derived.

## Provenance vocabulary

`provenance` is a non-empty list drawn from a controlled, vendor-neutral vocabulary. Every entry's evidence tier is one of:

- `corpus` — the hazard was observed in a real code-review corpus (panopticon's self-scan / PR-review runs).
- `tool-observed` — surfaced by automated review tooling or review skills. Deliberately vendor-neutral: the taxonomy is a public, CC-BY-SA-licensed catalog and does not name specific commercial tools or internal run/skill identifiers as provenance values.
- `gap-review` — added by a systematic gap-analysis pass over the taxonomy (e.g. filling a missing precursor/exploited-form pairing).
- `prior-art` — completed from an external taxonomy/standard to fill an obvious asymmetry (e.g. the exploited form of a defect whose precursor was observed). Budget-capped: entries grounded ONLY by prior-art (provenance carries `prior-art` and neither `corpus` nor `tool-observed`) must be ≤ 25% of a domain's entries. An entry that later gains a real corpus/tool observation no longer counts against the cap. `tools/validate.py` enforces this — a WARNING while the catalog is pre-1.0, a hard error at 1.0.
- `proof-backed` — a ground-truth-corpus finding with an executable exploit proof (e.g. a planted vulnerability in a calibration app): the hazard is proven reachable. Such an entry must carry the proof as an example; `tools/validate.py` enforces that.
- `owasp-align` / `asvs-align` / `openssf-align` / `cwe-align` — crosswalk alignment to a named open standard (OWASP Top 10, OWASP ASVS, OpenSSF, CWE respectively). `cwe-align` is reserved for future crosswalk-driven additions.

No other values are permitted. This is a pre-1.0 breaking change from the 0.1 vocabulary, which leaked vendor names (`coderabbit`, `copilot`), internal run/skill identifiers (`pr945`, `skills-class`, `simplify-skill`, `code-simplifier-agent`, `receiving-code-review-skill`), version-qualified corpus tags (`corpus-4x`, `corpus-2.3.0`), and source-specific gap-review tags (`deep-gap-review`, `gemini-gap-review`) into the public catalog; all of these now collapse to the neutral tiers above.

## Severity-modifier vocabulary

`severity_modifier` is a **consumer finding-field**, not an entry field: OCRDb defines the controlled reasons; a consumer records them per instance under its own disclosed discipline (panopticon: `severity_override {from, to, reason}`, advisor-checked). A modifier records the contextual reason an instance's grade departs from the entry's `default_severity`; it never mutates the catalog default, and trend lines still anchor to that default. The controlled set:

- `test-or-fixture-scope` — the finding is in test, fixture, or example code, not a production path.
- `operator-controlled-input` — the untrusted-input assumption does not hold; the input is operator-, CLI-, env-, or first-party-controlled, not attacker-reachable.
- `local-or-offline-context` — the deployment is LAN, desktop, single-user, or offline, not internet-facing.
- `regenerable-or-recoverable-data` — the affected data or artifact is regenerable (a cache, a derived file), so loss is recoverable.
- `dev-or-ci-tooling` — the artifact is development or CI tooling, not a shipped release artifact.
- `intentionally-public-value` — the value flagged as secret is public by design (an analytics ingest key, an OAuth public client id).
- `documented-accepted-risk` — the hazard is a documented, deliberate trade-off (an acknowledged benign race, a ruled architectural decision).
- `compensating-control-present` — a compensating control reduces the instance's impact (see disposition `control-present`).

## Finding disposition vocabulary

`disposition` is a **consumer finding-field**, not an entry field: it records a specific finding's state relative to the hazard, so a hardened codebase can be credited rather than read as mere absence of findings. It is set per instance by the consumer. The controlled set:

- `defect` — the hazard is present and undefended; the default a finding records.
- `control-present` — the hazard's code path exists but a compensating or mitigating control is in place (out-of-band integrity, SameSite, sandbox/attestation, fencing tokens, a protocol-mandated constraint).
- `not-applicable` — the hazard cannot arise here: a framework default handles it, the architecture precludes it, or the domain does not apply to the target (e.g. `AGT` on a non-agentic codebase).
- `correct-substrate` — the code demonstrates the correct handling of a hazard its code-family is prone to — a positive finding (a "bounded substrate", e.g. a money path that never uses float).

## Instance-disposition rules

- **Both vocabularies are consumer-applied.** OCRDb defines the terms and their meaning; it does not prescribe *when* a consumer assigns them (that is the consumer's disclosed, advisor-checked discipline), and it records no instance state.
- **`character` vs `disposition`.** `character` is **entry-level** — the finding-type's default nature (`defect | opportunity`). `disposition` is **instance-level** — a consumer's judgment about a specific finding. They are orthogonal: a `character: defect` type can have a `disposition: control-present` instance.
- **Neither changes `default_severity` or trends.** Severity is a property of the type; a `severity_modifier`-justified override is the consumer's per-instance verdict; trends anchor to the catalog default.
- **`control-present`, `not-applicable`, and `correct-substrate` are not gate-eligible defects** — they are informational or positive; consumers route them out of the fix queue.

## Domain routing for overlapping hazards

When one observation could be cited under more than one domain, route by *what the finding is about*, not by its phrasing:

- **An instance that breaks a contract or produces a wrong result → the correctness/behavioral home** (COD, or the domain that owns the specific hazard).
- **Two specifications that disagree with each other** — code vs. code, doc vs. doc, schema vs. producer, or documentation vs. the repository's actual structure — **→ the architecture home (ARC).**
- **Inert staleness** — a reference, path, or version out of date but breaking nothing (a drifted pointer, not a structural absence) — **→ the quality/maintainability home (QAL).**

When a hazard could plausibly home in two domains, route by:
- **OPS ↔ SEC** — an externally/maliciously triggered failure homes in SEC; an internal or systemic threshold / self-inflicted failure homes in OPS.
- **OPS ↔ ARC** — a deliberate architectural fail-open *decision* homes in ARC; runtime operational error-swallowing homes in OPS.
- **ACC ownership** — ACC exclusively owns user-facing assistive-technology defects; a UI-regression that is an AT defect routes to ACC, not QAL.
- **LNG ↔ DAT** — LNG owns locale-aware sorting/encoding of user-facing UI text; raw data-layer encoding stays DAT.

An entry's `criteria` may reference this principle to disambiguate a near-neighbour in another domain.
