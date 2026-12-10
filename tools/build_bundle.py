#!/usr/bin/env python3
"""OCRDb release-bundle builder.

Usage:
    python3 tools/build_bundle.py --version 0.1.0 [--domains-dir domains] [--out build]

Ingest is pinned to the repository's own domains/ (validate.assert_release_
domains_dir): a --domains-dir resolving anywhere else is refused loudly, so a
provisional/candidate skeleton can never enter a shipped bundle (§4).

Validates first (schema errors abort the build), then emits four
deterministic artifacts (byte-identical across runs — no timestamps):

    build/ocrdb-<ver>.json          full bundle (consumers vendor + pin this)
    build/ocrdb-<ver>.sarif.json    SARIF 2.1.0 toolComponent taxonomy export
    build/ocrdb-<ver>-menus.md      Gate C menu form: one line per entry,
                                    `CODE name (SEV)` under area/category
                                    headers, plus the domain guide — what
                                    reviewer prompts embed (area/category
                                    guides live in the guide TSV)
    build/ocrdb-<ver>-guide.tsv     one TSV row per domain/area/category/code,
                                    hierarchical key first, with the guide
                                    text — agents grep it instead of loading
                                    the catalog (tools/build_guide.py; absent
                                    for a catalog with no guides, pre-0.7.0)

Severity -> SARIF defaultConfiguration.level: CRITICAL/HIGH -> error,
MEDIUM -> warning, LOW/INFO -> note.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_guide  # noqa: E402
import validate as validate_mod  # noqa: E402

_VERSION_RE = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?")

SARIF_LEVEL = {"CRITICAL": "error", "HIGH": "error", "MEDIUM": "warning",
               "LOW": "note", "INFO": "note"}


def build_bundle(docs, version):
    domains = {}
    for doc in docs.values():
        dom = doc["domain"]
        domains[dom] = {
            "name": doc.get("name"),
            **({"guide": doc["guide"]} if doc.get("guide") else {}),
            "areas": doc.get("areas") or {},
            "entries": dict(sorted((doc.get("entries") or {}).items())),
        }
    return {"$schema": "ocrdb-bundle",
            "schema_version": "1.0",
            "version": version,
            "license": "CC BY-SA 4.0",
            "domains": dict(sorted(domains.items()))}


def build_sarif(bundle):
    taxa = []
    for dom in bundle["domains"].values():
        for code, e in dom["entries"].items():
            taxon = {
                "id": code,
                "name": e["name"],
                "shortDescription": {"text": e["name"].replace("-", " ")},
                "defaultConfiguration": {
                    "level": SARIF_LEVEL[e["default_severity"]]},
            }
            if e.get("definition"):
                taxon["fullDescription"] = {"text": e["definition"]}
            if e.get("status") == "deprecated":
                taxon["properties"] = {"deprecated": True,
                                       "supersededBy": e.get("superseded_by")}
            taxa.append(taxon)
    return {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/"
                   "master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {"name": "ocrdb-export",
                                "version": bundle["version"]}},
            "taxonomies": [{
                "name": "OCRDb",
                "version": bundle["version"],
                "informationUri": "https://github.com/panopticon-scanner/ocrdb",
                "organization": "OCRDb",
                "shortDescription": {"text": "Open Code Review Database"},
                "taxa": taxa,
            }],
            "results": [],
        }],
    }


def _guide_line(text):
    """A guide as one menu line (whitespace collapsed), or None when absent."""
    text = " ".join(str(text or "").split())
    return f"Guide: {text}" if text else None


def build_menus(bundle, guide_tsv=None):
    """The Gate C menus. `guide_tsv` is the rendered guide file, or None when
    the build writes none; the menus point at the file only when it exists."""
    ver = bundle["version"]
    lines = ["# OCRDb menus — Gate C form (generated; do not edit)",
             f"Version: {ver}"]
    if guide_tsv is not None:
        lines.append(f"Area and category guides: grep ocrdb-{ver}-guide.tsv by key, "
                     "e.g. '^COD-H'")
    lines.append("")
    for dom_code, dom in bundle["domains"].items():
        lines.append(f"# MENU {dom_code} ({dom['name']})")
        if g := _guide_line(dom.get("guide")):
            lines.extend([g, ""])
        for ak in sorted(dom["areas"]):
            a = dom["areas"][ak]
            lines.append(f"## {dom_code}-{ak} {a['name']}")
            for ck in sorted(a.get("categories") or {}):
                lines.append(f"### {dom_code}-{ak}{ck} {a['categories'][ck]}")
                for code, e in dom["entries"].items():
                    if code.startswith(f"{dom_code}-{ak}{ck}") \
                            and e.get("status") == "active":
                        lines.append(f"{code} {e['name']} ({e['default_severity']})")
        lines.append("")
    return "\n".join(lines) + "\n"


def _atomic_write(path, text):
    """Write `text` to `path` atomically: a temp file in the same directory
    then os.replace, so an interrupted build (OOM, timeout, Ctrl-C, ENOSPC)
    never leaves a truncated, half-written artifact at a published, vendored
    path (DB-002)."""
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


def main(argv=None, *, enforce_release_root=True):
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--domains-dir", default="domains")
    ap.add_argument("--out", default="build")
    ap.add_argument("--baseline", help="previous release bundle for the "
                                       "stability contract")
    args = ap.parse_args(argv)
    # The version names every output path (and a stale guide file to remove):
    # refuse anything but a plain semver before reading, writing or deleting.
    if not _VERSION_RE.fullmatch(args.version) or ".." in args.version:
        print(f"ERROR: --version {args.version!r} is not X.Y.Z[-pre]", file=sys.stderr)
        return 2

    # Refuse to build from a catalog outside the repository's own domains/, so a
    # provisional/candidate skeleton can never enter a shipped bundle (§4).
    # enforce_release_root is keyword-only and unreachable from argv -- only the
    # test suite opts out to exercise synthetic fixtures.
    if enforce_release_root:
        validate_mod.assert_release_domains_dir(args.domains_dir)
    docs = validate_mod.load_domains(args.domains_dir)
    errors, warnings, all_codes = validate_mod.validate_schema(docs)
    errors += validate_mod.domain_parity_errors(docs)
    if args.baseline:
        errors += validate_mod.validate_stability(all_codes, args.baseline)
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        print("build aborted: validation failed", file=sys.stderr)
        return 1

    bundle = build_bundle(docs, args.version)
    os.makedirs(args.out, exist_ok=True)
    paths = {
        "bundle": os.path.join(args.out, f"ocrdb-{args.version}.json"),
        "sarif": os.path.join(args.out, f"ocrdb-{args.version}.sarif.json"),
        "menus": os.path.join(args.out, f"ocrdb-{args.version}-menus.md"),
    }
    guide_path = os.path.join(args.out, f"ocrdb-{args.version}-guide.tsv")
    bundle_text = json.dumps(bundle, indent=2, sort_keys=True) + "\n"
    # Render the guide from the shipped JSON, not the YAML dicts: JSON keys are
    # strings, so an unquoted YAML category key (`1:`) matches its
    # category_guides entry here exactly as it does for a bundle consumer.
    guide = build_guide.render_guide_tsv(json.loads(bundle_text))
    if guide is not None:
        paths["guide"] = guide_path
    _atomic_write(paths["bundle"], bundle_text)
    _atomic_write(paths["sarif"],
                  json.dumps(build_sarif(bundle), indent=2, sort_keys=True) + "\n")
    _atomic_write(paths["menus"], build_menus(bundle, guide))
    if guide is not None:
        _atomic_write(paths["guide"], guide)
    elif os.path.lexists(guide_path):
        # A catalog with no guides ships no guide file: drop a stale one left
        # in --out by an earlier build of this same version.
        os.remove(guide_path)
    n = sum(len(d["entries"]) for d in bundle["domains"].values())
    print(f"built {n} entries -> {', '.join(sorted(paths.values()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
