#!/usr/bin/env python3
"""`make lint`: README.md and CHANGELOG.md name only crosswalks the catalog has.

A crosswalk standard named in either file (issue #50: the README once advertised
crosswalks no code carried) must be carried by at least one active code, in the
field the registry below names for it. A file, line and standard are named for
each one that is not.

Standards the docs cite only as references, with no field (OpenSSF as a
provenance tag, 12-Factor, SRE, Unicode, GDPR) and formats (SARIF) are not
crosswalks and are not in the registry. Adding a crosswalk field means adding
its row; tests/test_tools.py pins the registry.

Usage:
    python3 tools/check_standards.py

Exit codes: 0 = every named standard is carried, 1 = one is not.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = ("README.md", "CHANGELOG.md")

# (standard, name pattern, field path). "OWASP Top 10:2025" must never match the
# separate "OWASP Top 10 for Agentic Applications" list, so its pattern refuses
# a following "for".
REGISTRY = (
    ("CWE", re.compile(r"\bCWE\b"), ("cwe",)),
    ("OWASP ASVS", re.compile(r"\bASVS\b"), ("owasp", "asvs")),
    ("OWASP Top 10 for Agentic Applications",
     re.compile(r"\bTop 10 for Agentic Applications\b"), ("owasp", "agentic_2026")),
    ("OWASP Top 10:2025",
     re.compile(r"\bOWASP Top 10\b(?!\s+for\b)|\bTop 10:\s?2025\b"),
     ("owasp", "top10_2025")),
    ("ISO/IEC 5055", re.compile(r"\bISO(?:/IEC)?[- ]5055\b"), ("iso5055_measure",)),
    ("WCAG", re.compile(r"\bWCAG\b"), ("wcag",)),
)


def _field(entry, path):
    value = entry
    for key in path:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def carried(codes):
    """The registry standards at least one active code carries."""
    active = [e for e in codes.values() if e.get("status") == "active"]
    return {name for name, _rx, path in REGISTRY
            if any(_field(e, path) for e in active)}


def problems(texts, codes):
    """`(file, line number, standard, field)` for each named but uncarried standard."""
    have = carried(codes)
    out = []
    for fn, text in texts.items():
        for n, line in enumerate(text.splitlines(), 1):
            for name, rx, path in REGISTRY:
                if name not in have and rx.search(line):
                    out.append((fn, n, name, ".".join(path)))
    return out


def main(argv=None):
    texts = {}
    for fn in DOCS:
        with open(os.path.join(ROOT, fn), encoding="utf-8") as fh:
            texts[fn] = fh.read()
    docs = validate.load_domains(os.path.join(ROOT, "domains"))
    _errors, _warnings, codes = validate.validate_schema(docs)
    found = problems(texts, codes)
    for fn, n, name, field in found:
        print(f"ERROR: {fn}:{n}: names {name}, but no active code carries "
              f"`{field}`", file=sys.stderr)
    print(f"{len(DOCS)} files checked against {len(REGISTRY)} crosswalk standards: "
          f"{len(found)} uncarried mention(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
