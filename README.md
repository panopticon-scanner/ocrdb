# OCRDb — Open Code Review Database

A hierarchical, severity-graded database of code-review finding types — security,
correctness, architecture, tests, and quality — with stable identifiers
(`SEC-A1A`), CWE mappings for about half the catalog, and a SARIF taxonomy export.
OWASP ASVS 5.0 mappings cover 48 of the 87 SEC codes and one DAT code. ASVS is a
web-application security standard, so most data and operations codes have no ASVS
requirement to map to. OWASP Top 10 for Agentic Applications mappings cover 6 of the 16 AGT codes.
WCAG 2.2 success criteria are listed on 10 of the 11 ACC codes.
ISO-5055 measures (security, reliability, performance efficiency, maintainability) are set on 58 codes.
They are derived from each code's `cwe` through CISQ's published list of the ISO/IEC 5055
measures (<https://www.it-cisq.org/coding-rules/>, read 2026-12-24). They have not been
checked against the ISO/IEC 5055 text itself, and they are characteristic-level labels, not
a claim of ISO conformance. The OWASP Top 10:2025 field is defined in the schema but not yet populated.

**Status: pre-1.0.** Public while the schema and seed taxonomy form; codes may still change before 1.0.
No domain is ratified until 1.0 — each domain carries a derived lifecycle stage
(provisional → draft → approved → ratified); see the ladder in
[`RATIFICATION.md`](RATIFICATION.md).
We start honestly: OCRDb offers the community a solid, evidence-grounded starting
point — not the authoritative answer.

## Browse the catalog

- **[`CATALOG.md`](CATALOG.md)** — the whole tree, rendered by GitHub. Browse in-repo, no tooling.
- **`build/ocrdb-<ver>.html`** — a self-contained, searchable/filterable page. Open it locally; drops into a static site or GitHub Pages later, unchanged.

Both are generated from `domains/` by `tools/build_catalog.py` (run at each release) — they never drift from the source.

## Repository layout

- `CHARTER.md` — founding principles, gap analysis, license posture
- `RATIFICATION.md` — the canonical domain-lifecycle ladder (provisional → draft → approved → ratified) + the 0.1 ratification-session record
- `SCHEMA.md` — entry schema + stability contract (normative)
- `domains/` — the taxonomy content (source of truth)
- `build/` — generated per release: JSON bundle, SARIF taxonomy export, Gate C menus, catalog HTML
- `build/ocrdb-<ver>-guide.tsv` — (0.7.0+) one tab-separated row per domain, area, category and code, hierarchical key first, with the guide text: review agents grep it for the rows they need rather than load the whole catalog
- `tools/` — `validate.py`, `build_bundle.py`, `build_guide.py`, `build_catalog.py` (Python 3 stdlib + PyYAML), and `check_catalog.py`

`make setup` once, then `make check`, verifies everything CI checks: the catalog validates, the
tests pass, no published file under `build/` has changed, and the newest release's generated
files match its bundle. `make help` lists the rest.

First consumer: [panopticon](https://github.com/panopticon-scanner/panopticon) (5.0).

## License

Taxonomy content: **CC BY-SA 4.0** (share-alike). Tooling (`tools/`): MIT, except `tools/iso5055_cisq.json`, which records CISQ's list for attribution and derivation. See [`LICENSE`](LICENSE).
