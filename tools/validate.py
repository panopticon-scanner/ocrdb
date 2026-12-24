#!/usr/bin/env python3
"""OCRDb domain-file validator: schema + stability contract.

Usage:
    python3 tools/validate.py [--domains-dir domains] [--baseline build/ocrdb-<prev>.json]

Exit codes: 0 = clean (warnings allowed), 1 = schema/stability errors.

Ingest is pinned to the repository's own domains/ (assert_release_domains_dir):
a --domains-dir resolving anywhere else, or a symlink escaping the dir, is
refused loudly so a provisional/candidate skeleton can never be built or blessed
as valid (candidate-domain-protocol §4).

Schema checks are hard errors. Single-homing (RATIFICATION big rock #0)
is enforced by construction — the catalog is a clean rewrite with no
cross-domain duplicate names. Cross-domain duplicate names remain a
WARNING here as a mechanical backstop, not a gate on that rule.

The stability contract (SCHEMA.md) activates at the 1.0 release:
with --baseline pointing at the previous release bundle, a code that
disappears or changes `name` is a hard error; `status: deprecated` with
`superseded_by` is the only sanctioned correction path.
"""
import argparse
import json
import os
import re
import sys

try:
    import yaml
except ImportError:  # build tooling fails loudly — no degraded builds
    sys.exit("tools/validate.py requires PyYAML (pip install pyyaml)")

CODE_RE = re.compile(r"^([A-Z]{3})-([A-Z])([1-9])([A-Z])$")
# All ten domains are active and carry real entries (0.3.0: OPS/ACC/LNG
# activated after seeding — see CHANGELOG). Each has a <DOM>-X0X gap sentinel.
ACTIVE_DOMAINS = {"SEC", "COD", "ARC", "TST", "QAL", "AGT", "DAT",
                   "OPS", "ACC", "LNG"}
# Historical bridge from the 0.3.0 seed-before-activate phase (Tasks 1-3):
# domains seeded but not yet promoted into ACTIVE_DOMAINS. Now empty — OPS/
# ACC/LNG graduated above. Kept (rather than deleted) because
# domain_parity_errors below is defined against ACTIVE_DOMAINS |
# SEEDED_INCUBATING; a future incubating-seed round can repopulate it without
# touching that invariant.
SEEDED_INCUBATING = set()
ALL_DOMAINS = ACTIVE_DOMAINS
# The gap sentinel <DOM>-X0X is a RESERVED NON-ENTRY form: `0` is a reserved
# category digit and `X` a reserved area/issue letter, so it deliberately fails
# the strict entry CODE_RE. It is recognized here, never validated as an entry.
FALLBACK_RE = re.compile(r"^(%s)-X0X$" % "|".join(sorted(ALL_DOMAINS)))


def is_fallback_code(code):
    """True iff `code` is a recognized <DOM>-X0X gap sentinel."""
    return bool(FALLBACK_RE.match(str(code)))


# Flip to False at the 1.0 release: pre-1.0 the prior-art budget over-run is a
# WARNING (visible curation signal); at 1.0 it becomes a hard build error.
INCUBATING = True
PRIOR_ART_BUDGET = 0.25

CWE_RE = re.compile(r"^CWE-\d+$")
# `owasp` crosswalk keys (SCHEMA "`owasp`"): the edition rides in the key, so a
# mapping never has to guess which numbering an ID belongs to.
OWASP_KEYS = {"top10_2025", "asvs", "agentic_2026"}
OWASP_TOP10_RE = re.compile(r"^A(0[1-9]|10)$")
OWASP_ASI_RE = re.compile(r"^ASI(0[1-9]|10)$")
# `wcag`: WCAG 2.2 success-criterion numbers, <principle>.<guideline>.<criterion>.
WCAG_SC_RE = re.compile(r"^[1-4]\.[1-9]\d?\.[1-9]\d?$")
ASVS_RE = re.compile(r"^v\d+\.\d+\.\d+-\d+\.\d+\.\d+$")
# `iso5055_measure` is DERIVED from `cwe` through CISQ's published list of the
# ISO/IEC 5055 measures (tools/iso5055_cisq.json, SCHEMA "`iso5055_measure`"),
# in this order. It is checked both ways so the two fields cannot drift.
ISO5055_MEASURES = ("security", "reliability", "performance-efficiency",
                    "maintainability")
ISO5055_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "iso5055_cisq.json")
AUTOMATED_BY_RE = re.compile(r"^[a-z0-9_-]+:[A-Za-z0-9._@/+-]+$")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEVERITIES = {"INFO", "LOW", "MEDIUM", "HIGH", "CRITICAL"}
STATUSES = {"active", "deprecated"}
CHARACTERS = {"defect", "opportunity"}
PROVENANCE_VOCAB = {"corpus", "tool-observed", "gap-review", "prior-art",
                    "owasp-align", "asvs-align", "openssf-align", "cwe-align",
                    "proof-backed"}
# proof-backed = a ground-truth-corpus finding with an executable exploit proof
# (e.g. a planted BursarBuddy vulnerability). Distinct from `corpus` (observed in
# real repos) and `prior-art` (a cited standard): the hazard is proven reachable.
# Such entries MUST carry the proof as an example (enforced in validate_schema).

# Consumer-side finding-field vocabularies (Tier 3). These describe a per-INSTANCE
# judgment a consumer records under its own disclosed discipline (e.g. panopticon's
# advisor-checked severity_override / finding disposition). They are DELIBERATELY
# NOT validated against domains/ entries — OCRDb defines the terms, not their use.
SEVERITY_MODIFIER_VOCAB = {
    "test-or-fixture-scope", "operator-controlled-input", "local-or-offline-context",
    "regenerable-or-recoverable-data", "dev-or-ci-tooling", "intentionally-public-value",
    "documented-accepted-risk", "compensating-control-present"}
DISPOSITION_VOCAB = {
    "defect", "control-present", "not-applicable", "correct-substrate"}


class _DuplicateKeyError(ValueError):
    """A domains/*.yml mapping declared the same key twice."""


class _NoDupLoader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate mapping keys instead of silently
    keeping the last value (PyYAML's default). A duplicated entry code would
    otherwise drop an entry from the catalog with no error at all (DB-001)."""


def _construct_mapping_no_dup(loader, node, deep=False):
    loader.flatten_mapping(node)
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise _DuplicateKeyError(
                "duplicate key %r at line %d"
                % (key, key_node.start_mark.line + 1))
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_NoDupLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping_no_dup)


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The release catalog lives at exactly <repo>/domains. Both CLIs (validate.main
# and build_bundle.main) refuse to ingest from anywhere else, so a provisional or
# candidate skeleton -- authored in OCRDb's own YAML shape but living in a panel
# directory, never in domains/ -- can never be built into a shipped bundle
# (candidate-domain-protocol §4). This ingest-boundary pin is complementary to
# domain_parity_errors below, which is a content backstop on the domain field.
CANONICAL_DOMAINS_DIR = os.path.realpath(os.path.join(REPO_ROOT, "domains"))


def assert_release_domains_dir(domains_dir):
    """Refuse, loudly, to ingest a domains dir other than the repository's own
    <repo>/domains. Called by both CLIs before any file is read. Paths are
    compared after realpath resolution, so a relative or dotted spelling that
    resolves to the canonical directory is accepted."""
    given = os.path.realpath(domains_dir)
    if given != CANONICAL_DOMAINS_DIR:
        raise SystemExit(
            f"refusing to ingest domains from {given!r}: only the repository "
            f"catalog {CANONICAL_DOMAINS_DIR!r} may be built -- provisional or "
            f"candidate skeletons must never enter a shipped bundle")


def load_domains(domains_dir):
    docs = {}
    dir_real = os.path.realpath(domains_dir)
    for fn in sorted(os.listdir(domains_dir)):
        if fn.endswith((".yml", ".yaml")):
            full = os.path.join(domains_dir, fn)
            # A file that resolves outside the ingest directory (e.g. a symlink
            # smuggling a panel skeleton in through domains/) must never be
            # ingested -- refuse loudly rather than follow it (§4).
            if os.path.commonpath([dir_real, os.path.realpath(full)]) != dir_real:
                raise SystemExit(
                    f"{fn}: resolves outside {domains_dir!r} -- refusing to "
                    f"ingest a file from outside the catalog directory")
            with open(full, encoding="utf-8") as fh:
                # _NoDupLoader subclasses yaml.SafeLoader (no arbitrary-type
                # construction); drive it via get_single_data() -- exactly what
                # yaml.load does internally -- so the safe loader stays explicit.
                loader = _NoDupLoader(fh)
                try:
                    docs[fn] = loader.get_single_data()
                except _DuplicateKeyError as e:
                    raise SystemExit(f"{fn}: {e}")
                finally:
                    loader.dispose()
    return docs


_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _has_control_char(value):
    """True if `value` is a string carrying a C0/DEL control character (tab,
    newline, carriage return excepted). Free-text catalog display fields flow
    into the HTML and SARIF generators, so control bytes are rejected at the
    source (SEC-102, defense in depth with the generators' own escaping)."""
    return isinstance(value, str) and bool(_CTRL_RE.search(value))


SEVERITY_ORDER = ["INFO", "LOW", "MEDIUM", "HIGH", "CRITICAL"]


def _clean_text(value):
    """A non-empty string with no control character (guides, rung conditions)."""
    return isinstance(value, str) and bool(value.strip()) and not _has_control_char(value)


def severity_range_errors(ctx, default, rng):
    """Errors in one entry's `severity_range` (0.7.0, SCHEMA "Severity range").

    floor <= default_severity <= ceiling; every raise_when rung lands above the
    default and at most the ceiling, every lower_when rung below the default and
    at least the floor; a ceiling above the default needs a rung that reaches
    it (so no grade is permitted without its carve-out), and likewise a floor
    below it. Each rung's condition is clean, non-empty text."""
    errors = []
    if not isinstance(rng, dict):
        return [f"{ctx}: severity_range must be a mapping"]
    unknown = set(rng) - {"floor", "ceiling", "raise_when", "lower_when"}
    if unknown:
        errors.append(f"{ctx}: severity_range has unknown keys {sorted(unknown)}")
    floor, ceiling = rng.get("floor"), rng.get("ceiling")
    if floor not in SEVERITIES or ceiling not in SEVERITIES or default not in SEVERITIES:
        return errors + [f"{ctx}: severity_range floor/ceiling must be in {sorted(SEVERITIES)}"]
    lo, d, hi = (SEVERITY_ORDER.index(x) for x in (floor, default, ceiling))
    if not lo <= d <= hi:
        errors.append(f"{ctx}: severity_range must satisfy floor <= default_severity <= "
                      f"ceiling ({floor} / {default} / {ceiling})")
    reached = {"raise_when": set(), "lower_when": set()}
    for key, ok in (("raise_when", lambda t: d < t <= hi), ("lower_when", lambda t: lo <= t < d)):
        rungs = rng.get(key) or []
        if not isinstance(rungs, list):
            errors.append(f"{ctx}: severity_range.{key} must be a list")
            continue
        for i, r in enumerate(rungs):
            if not isinstance(r, dict) or set(r) != {"to", "condition"}:
                errors.append(f"{ctx}: severity_range.{key}[{i}] must be {{to, condition}}")
                continue
            if r["to"] not in SEVERITIES or not ok(SEVERITY_ORDER.index(r["to"])):
                errors.append(f"{ctx}: severity_range.{key}[{i}] to {r['to']!r} is outside "
                              f"its side of the range")
            else:
                reached[key].add(SEVERITY_ORDER.index(r["to"]))
            if not _clean_text(r["condition"]):
                errors.append(f"{ctx}: severity_range.{key}[{i}] condition must be clean text")
    if hi > d and hi not in reached["raise_when"]:
        errors.append(f"{ctx}: severity_range ceiling {ceiling} has no raise_when rung reaching it")
    if lo < d and lo not in reached["lower_when"]:
        errors.append(f"{ctx}: severity_range floor {floor} has no lower_when rung reaching it")
    return errors


def iso5055_cwes(path=ISO5055_DATA):
    """`{measure: set of CWE ids}`: each measure's parents and contributing
    children from the committed CISQ list."""
    with open(path, encoding="utf-8") as fh:
        measures = json.load(fh)["measures"]
    if tuple(measures) != ISO5055_MEASURES:
        raise ValueError(f"{path}: measures must be {list(ISO5055_MEASURES)}")
    return {m: set(tree) | {c for kids in tree.values() for c in kids}
            for m, tree in measures.items()}


def derived_iso5055(cwes, lists):
    """The measures a `cwe` list derives to, by exact CWE id, in vocabulary order."""
    have = set(cwes or [])
    return [m for m in ISO5055_MEASURES if have & lists[m]]


def iso5055_errors(ctx, entry, lists):
    """`iso5055_measure` must be exactly what the entry's `cwe` derives to."""
    want = derived_iso5055(entry.get("cwe"), lists)
    if "iso5055_measure" not in entry:
        return ([f"{ctx}: iso5055_measure missing: cwe derives {want} through "
                 "the CISQ list (tools/iso5055_cisq.json)"] if want else [])
    got = entry["iso5055_measure"]
    if not isinstance(got, list) or not got:
        return [f"{ctx}: iso5055_measure must be a non-empty list"]
    bad = [m for m in got if m not in ISO5055_MEASURES]
    if bad:
        return [f"{ctx}: iso5055_measure {bad!r} not in {list(ISO5055_MEASURES)}"]
    if got != want:
        return [f"{ctx}: iso5055_measure {got} is not what cwe derives through the "
                f"CISQ list: {want or 'nothing (remove the field)'}"]
    return []


def wcag_errors(ctx, entry):
    """Shape of an entry's `wcag` list (WCAG 2.2 success criteria), or []."""
    if "wcag" not in entry:
        return []
    scs = entry["wcag"]
    if not isinstance(scs, list) or not scs:
        return [f"{ctx}: wcag must be a non-empty list"]
    errors = [f"{ctx}: wcag entry {sc!r} must be a WCAG success criterion "
              "'<principle>.<guideline>.<criterion>' string, e.g. '4.1.2'"
              for sc in scs if not (isinstance(sc, str) and WCAG_SC_RE.match(sc))]
    if len(set(map(str, scs))) != len(scs):
        errors.append(f"{ctx}: wcag repeats a success criterion")
    return errors


def owasp_errors(ctx, entry):
    """Shape of an entry's `owasp` crosswalk, or [] when it has none."""
    if "owasp" not in entry:
        return []
    ow = entry["owasp"]
    if not isinstance(ow, dict) or not ow:
        return [f"{ctx}: owasp must be a non-empty mapping"]
    errors = [f"{ctx}: owasp key {k!r} not in {sorted(OWASP_KEYS)}"
              for k in ow if k not in OWASP_KEYS]
    if "top10_2025" in ow and not (isinstance(ow["top10_2025"], str)
                                   and OWASP_TOP10_RE.match(ow["top10_2025"])):
        errors.append(f"{ctx}: owasp.top10_2025 {ow['top10_2025']!r} must be one of "
                      "A01-A10")
    for key, rx, form in (("agentic_2026", OWASP_ASI_RE, "ASI01-ASI10"),
                          ("asvs", ASVS_RE, "'v<ver>-<ch>.<sec>.<req>'")):
        if key not in ow:
            continue
        ids = ow[key]
        if not isinstance(ids, list) or not ids:
            errors.append(f"{ctx}: owasp.{key} must be a non-empty list")
            continue
        for i in ids:
            if not (isinstance(i, str) and rx.match(i)):
                errors.append(f"{ctx}: owasp.{key} entry {i!r} must be {form}")
        if len(set(map(str, ids))) != len(ids):
            errors.append(f"{ctx}: owasp.{key} repeats an ID")
    return errors


def validate_schema(docs, iso5055_lists=None):
    errors, warnings = [], []
    if iso5055_lists is None:
        iso5055_lists = iso5055_cwes()
    all_codes = {}
    names_by_domain = {}
    domains_seen = {}
    for fn, doc in docs.items():
        if not isinstance(doc, dict) or "domain" not in doc:
            errors.append(f"{fn}: missing top-level 'domain'")
            continue
        dom = doc["domain"]
        if dom in domains_seen:
            errors.append(f"{fn}: domain {dom} already declared by "
                          f"{domains_seen[dom]}")
        domains_seen[dom] = fn
        areas = doc.get("areas") or {}
        entries = doc.get("entries") or {}
        if "guide" in doc and not _clean_text(doc["guide"]):
            errors.append(f"{fn}: domain 'guide' must be clean text")
        if not doc.get("name"):
            errors.append(f"{fn}: missing domain display 'name'")
        elif _has_control_char(doc["name"]):
            errors.append(f"{fn}: domain display 'name' has a control character")
        # Area/category display names feed the catalog generators via direct
        # a['name'] indexing; validate them here so a missing/blank name is a
        # schema error, not a downstream KeyError at build time (COD001), and
        # reject control characters in them (SEC-102).
        for al, a in areas.items():
            if not isinstance(a, dict) or not a.get("name"):
                errors.append(f"{fn}: area {al} missing display 'name'")
                continue
            if _has_control_char(a["name"]):
                errors.append(f"{fn}: area {al} display 'name' has a control character")
            if "guide" in a and not _clean_text(a["guide"]):
                errors.append(f"{fn}: area {al} 'guide' must be clean text")
            cguides = a.get("category_guides") or {}
            if not isinstance(cguides, dict):
                errors.append(f"{fn}: area {al} category_guides must be a mapping")
                cguides = {}
            cats = {str(k) for k in (a.get("categories") or {})}
            for ck, g in cguides.items():
                if str(ck) not in cats:
                    errors.append(f"{fn}: area {al} category_guides {ck} is not a category")
                elif not _clean_text(g):
                    errors.append(f"{fn}: area {al} category_guides {ck} must be clean text")
            for ck, cn in (a.get("categories") or {}).items():
                if not isinstance(cn, str) or not cn:
                    errors.append(f"{fn}: area {al} category {ck} "
                                  "missing display name")
                elif _has_control_char(cn):
                    errors.append(f"{fn}: area {al} category {ck} display name "
                                  "has a control character")
        for code, e in entries.items():
            ctx = f"{fn}:{code}"
            m = CODE_RE.match(code)
            if not m:
                errors.append(f"{ctx}: code does not match DOM-A1B grammar")
                continue
            cdom, area, cat, _ = m.groups()
            if cdom != dom:
                errors.append(f"{ctx}: code domain {cdom} != file domain {dom}")
            a = areas.get(area)
            if a is None:
                errors.append(f"{ctx}: area {area} not in areas header")
            elif str(cat) not in {str(k) for k in (a.get("categories") or {})}:
                errors.append(f"{ctx}: category {cat} not under area {area}")
            name = e.get("name")
            if not name or not NAME_RE.match(str(name)):
                errors.append(f"{ctx}: name missing or not kebab-case: {name!r}")
            # Free-text entry fields reach the HTML/SARIF generators; require
            # clean strings so no control byte enters the catalog (SEC-102).
            for i, ex in enumerate(e.get("examples") or []):
                if not isinstance(ex, str) or _has_control_char(ex):
                    errors.append(f"{ctx}: examples[{i}] must be clean text "
                                  "(string, no control characters)")
            defn = e.get("definition")
            if defn is not None and (not isinstance(defn, str)
                                     or _has_control_char(defn)):
                errors.append(f"{ctx}: definition must be clean text "
                              "(string, no control characters)")
            if e.get("default_severity") not in SEVERITIES:
                errors.append(f"{ctx}: default_severity {e.get('default_severity')!r} "
                              f"not in {sorted(SEVERITIES)}")
            if e.get("status") not in STATUSES:
                errors.append(f"{ctx}: status {e.get('status')!r} not in {sorted(STATUSES)}")
            prov = e.get("provenance")
            if not isinstance(prov, list) or not prov:
                errors.append(f"{ctx}: provenance must be a non-empty list")
            for p in prov if isinstance(prov, list) else []:
                if p not in PROVENANCE_VOCAB:
                    errors.append(f"{ctx}: provenance {p!r} not in vocabulary")
            # proof-backed entries must carry the proof as an example (0.4.0):
            # "intentionally thin, but proof-required" — the ground-truth citation
            # is only credible if the reachable proof travels with it.
            if "proof-backed" in (prov if isinstance(prov, list) else []) \
                    and not e.get("examples"):
                errors.append(f"{ctx}: proof-backed provenance requires at least "
                              f"one example (cite the executable proof)")
            if e.get("status") == "deprecated" and not e.get("superseded_by"):
                errors.append(f"{ctx}: deprecated without superseded_by")
            if e.get("status") != "deprecated" and e.get("superseded_by"):
                errors.append(f"{ctx}: superseded_by on a non-deprecated entry")
            if "character" in e and e["character"] not in CHARACTERS:
                errors.append(f"{ctx}: character {e['character']!r} not in {sorted(CHARACTERS)}")
            errors.extend(owasp_errors(ctx, e))
            errors.extend(iso5055_errors(ctx, e, iso5055_lists))
            errors.extend(wcag_errors(ctx, e))
            for w in e.get("cwe") or []:
                if not (isinstance(w, str) and CWE_RE.match(w)):
                    errors.append(f"{ctx}: cwe {w!r} must be a 'CWE-<n>' string")
            ab = e.get("automated_by")
            if ab is not None:
                if not isinstance(ab, list):
                    errors.append(f"{ctx}: automated_by must be a list")
                else:
                    for r in ab:
                        if not (isinstance(r, str) and AUTOMATED_BY_RE.match(r)):
                            errors.append(f"{ctx}: automated_by {r!r} must be "
                                          f"'tool:rule-id'")
            if "severity_range" in e:
                errors += severity_range_errors(ctx, e.get("default_severity"),
                                                e["severity_range"])
            crit = e.get("criteria")
            if crit is not None and not _clean_text(crit):
                errors.append(f"{ctx}: criteria must be clean text")
            if "recurrence" in e and (not isinstance(e["recurrence"], int)
                                      or e["recurrence"] < 1):
                errors.append(f"{ctx}: recurrence must be a positive int")
            all_codes[code] = e
            names_by_domain.setdefault(dom, {}).setdefault(str(name), []).append(code)
    # superseded_by must point at a real code
    for code, e in all_codes.items():
        tgt = e.get("superseded_by")
        if tgt and tgt not in all_codes:
            errors.append(f"{code}: superseded_by {tgt} does not exist")
        for ref in e.get("see_also") or []:
            if ref not in all_codes:
                errors.append(f"{code}: see_also {ref} does not exist")
            elif code not in (all_codes[ref].get("see_also") or []):
                errors.append(f"{code}: see_also {ref} not reciprocal "
                              f"({ref} does not see_also {code})")
    # duplicate names: hard error within a domain, warning across domains
    # (single-homing is enforced by construction post-clean-rewrite; the
    #  cross-domain warning is a mechanical backstop — see module docstring)
    cross = {}
    for dom, names in names_by_domain.items():
        for name, codes in names.items():
            if len(codes) > 1:
                errors.append(f"{dom}: name {name!r} used by {codes}")
            cross.setdefault(name, []).extend(codes)
    for name, codes in sorted(cross.items()):
        if len({c[:3] for c in codes}) > 1:
            warnings.append(f"cross-domain duplicate name {name!r}: {codes} "
                            f"(big rock #0 single-homing)")
    return errors, warnings, all_codes


def prior_art_budget_issues(all_codes):
    """Per-domain prior-art budget check.

    An entry is "ungrounded" when its provenance lists prior-art but has
    neither corpus nor tool-observed backing. Each domain must keep those
    ungrounded entries at or below PRIOR_ART_BUDGET (25%). Returns one
    message per over-budget domain (empty list if all are within budget).
    """
    from collections import defaultdict
    total, ungrounded = defaultdict(int), defaultdict(int)
    for code, e in all_codes.items():
        dom = code[:3]
        total[dom] += 1
        prov = set(e.get("provenance") or [])
        if "prior-art" in prov and not (prov & {"corpus", "tool-observed"}):
            ungrounded[dom] += 1
    out = []
    for dom in sorted(total):
        n, u = total[dom], ungrounded[dom]
        if n and u > PRIOR_ART_BUDGET * n:
            out.append(f"prior-art budget: {dom} has {u}/{n} ungrounded "
                       f"prior-art entries ({u / n:.0%} > "
                       f"{PRIOR_ART_BUDGET:.0%})")
    return out


def domain_parity_errors(docs):
    """Full-catalog invariant: the domains present on disk are exactly
    ACTIVE_DOMAINS + SEEDED_INCUBATING. Called from the CLI/build, NOT from validate_schema
    (which also runs on synthetic single-domain fixtures)."""
    present = {d.get("domain") for d in docs.values()
               if isinstance(d, dict) and d.get("domain")}
    expected = ACTIVE_DOMAINS | SEEDED_INCUBATING
    if present == expected:
        return []
    return [f"domain-list parity: on-disk domains {sorted(present)} != "
            f"expected (missing {sorted(expected - present)}, "
            f"unexpected {sorted(present - expected)})"]


def validate_stability(all_codes, baseline_path):
    """Previous-release codes may never disappear or change name."""
    errors = []
    with open(baseline_path, encoding="utf-8") as fh:
        base = json.load(fh)
    base_entries = {}
    for dom in base.get("domains", {}).values():
        base_entries.update(dom.get("entries", {}))
    for code, be in base_entries.items():
        cur = all_codes.get(code)
        if cur is None:
            errors.append(f"stability: {code} existed in baseline and is GONE "
                          f"(deprecate, never delete)")
        elif cur.get("name") != be.get("name"):
            errors.append(f"stability: {code} renamed {be.get('name')!r} -> "
                          f"{cur.get('name')!r} (names are immutable)")
        elif cur.get("default_severity") != be.get("default_severity") \
                and be.get("default_severity") is not None:
            errors.append(f"stability: {code} default_severity "
                          f"{be.get('default_severity')!r} -> "
                          f"{cur.get('default_severity')!r} "
                          f"(severity is immutable post-freeze)")
    return errors


def main(argv=None, *, enforce_release_root=True):
    ap = argparse.ArgumentParser()
    ap.add_argument("--domains-dir", default="domains")
    ap.add_argument("--baseline", help="previous release bundle JSON for the "
                                       "stability contract")
    args = ap.parse_args(argv)
    # Refuse to validate a catalog outside the repository's own domains/ (§4).
    # enforce_release_root is keyword-only and unreachable from argv -- only the
    # test suite opts out to exercise synthetic fixtures.
    if enforce_release_root:
        assert_release_domains_dir(args.domains_dir)
    docs = load_domains(args.domains_dir)
    if not docs:
        print(f"no domain files found under {args.domains_dir}", file=sys.stderr)
        return 1
    errors, warnings, all_codes = validate_schema(docs)
    errors += domain_parity_errors(docs)
    budget = prior_art_budget_issues(all_codes)
    if INCUBATING:
        warnings += budget
    else:
        errors += budget
    if args.baseline:
        errors += validate_stability(all_codes, args.baseline)
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"{len(all_codes)} entries across {len(docs)} domain files: "
          f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
