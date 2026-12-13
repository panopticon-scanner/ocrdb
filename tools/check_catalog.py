#!/usr/bin/env python3
"""`make catalog`: what a release publishes never changes, and what is generated
matches what it is generated from.

Usage:
    python3 tools/check_catalog.py --base <git ref>

Two checks, both read-only:

1. Published files never change. Every file under build/ at ``--base`` (main, or
   on a push to main the commit before it) must be in the checkout, byte for
   byte. New files are always allowed: that is how a release adds itself.
   A code may still change between releases until 1.0 (CONTRIBUTING.md); what may
   not change is a file a release already shipped.

2. Generated files match their source. For the newest release under build/, the
   SARIF export, the menus, the guide TSV, the HTML view and CATALOG.md are
   rebuilt in memory from its bundle and must equal what is committed.

Exit codes: 0 = both hold, 1 = a check failed, 2 = it could not be checked.
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_bundle  # noqa: E402
import build_catalog  # noqa: E402
import build_guide  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLE_RE = re.compile(r"ocrdb-(\d+)\.(\d+)\.(\d+)\.json")


def git(root, *args):
    proc = subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)
    if proc.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(args),
                                           proc.stderr.decode("utf-8", "replace").strip()))
    return proc.stdout


def published_problems(root, base):
    """Every file under build/ at `base` that is missing or different here."""
    names = git(root, "ls-tree", "-r", "-z", "--name-only", base, "--", "build/").split(b"\0")
    problems = []
    for name in filter(None, names):
        path = os.path.join(root, os.fsdecode(name))
        expected = git(root, "cat-file", "blob", "%s:%s" % (base, os.fsdecode(name)))
        try:
            with open(path, "rb") as fh:
                actual = fh.read()
        except FileNotFoundError:
            problems.append("%s: published, and now missing" % os.fsdecode(name))
            continue
        if actual != expected:
            problems.append("%s: published, and now changed" % os.fsdecode(name))
    return problems


def newest_bundle(root):
    found = [(tuple(map(int, m.groups())), name)
             for name in os.listdir(os.path.join(root, "build"))
             for m in [BUNDLE_RE.fullmatch(name)] if m]
    if not found:
        raise RuntimeError("no release bundle under build/")
    return max(found)[1]


def generated_problems(root, bundle_name):
    """Each generated file of the newest release that does not match its bundle."""
    with open(os.path.join(root, "build", bundle_name), encoding="utf-8") as fh:
        bundle = json.load(fh)
    version = bundle["version"]
    guide = build_guide.render_guide_tsv(bundle)
    expected = {
        "build/ocrdb-%s.sarif.json" % version:
            json.dumps(build_bundle.build_sarif(bundle), indent=2, sort_keys=True) + "\n",
        "build/ocrdb-%s-menus.md" % version: build_bundle.build_menus(bundle, guide),
        "build/ocrdb-%s.html" % version: build_catalog.build_html(bundle),
        "CATALOG.md": build_catalog.build_markdown(bundle),
    }
    if guide is not None:
        expected["build/ocrdb-%s-guide.tsv" % version] = guide
    problems = []
    for rel, text in expected.items():
        try:
            with open(os.path.join(root, rel), encoding="utf-8", newline="") as fh:
                committed = fh.read()
        except FileNotFoundError:
            problems.append("%s: missing (it is generated from %s)" % (rel, bundle_name))
            continue
        if committed != text:
            problems.append("%s: does not match what %s generates" % (rel, bundle_name))
    return problems


def main(argv=None, root=ROOT):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="the commit published files are read from")
    args = ap.parse_args(argv)
    try:
        bundle_name = newest_bundle(root)
        problems = published_problems(root, args.base) + generated_problems(root, bundle_name)
    except (RuntimeError, OSError, ValueError, KeyError) as exc:
        print("catalog: could not check: %s" % exc, file=sys.stderr)
        return 2
    for problem in problems:
        print("catalog: %s" % problem, file=sys.stderr)
    if problems:
        return 1
    print("catalog: published files unchanged since %s; %s and its generated files agree"
          % (args.base, bundle_name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
