import contextlib
import copy
import glob
import io
import json
import os
# subprocess: test-only, runs the local CLI under test with a fixed trusted argv
import subprocess  # nosec B404
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_bundle  # noqa: E402
import validate  # noqa: E402


def _real_docs():
    return validate.load_domains(os.path.join(ROOT, "domains"))


def _codes():
    docs = _real_docs()
    return {c: e for d in docs.values() for c, e in (d.get("entries") or {}).items()}


def _entries_map(bundle):
    """code -> entry dict, pulled from a built bundle's domains/entries shape."""
    return {c: e for dom in bundle["domains"].values() for c, e in dom["entries"].items()}


class TestValidateRealDraft(unittest.TestCase):
    def test_draft_has_no_schema_errors(self):
        errors, warnings, codes = validate.validate_schema(_real_docs())
        self.assertEqual(errors, [])
        self.assertEqual(len(codes), 457)

    def test_single_homing_ratified_no_cross_domain_duplicates(self):
        # Ratified 0.1: single-homing (big rock #0) resolved every cross-domain
        # duplicate, so the validator surfaces NO duplicate-name warnings.
        _, warnings, _ = validate.validate_schema(_real_docs())
        dup = [w for w in warnings if "cross-domain duplicate" in w]
        self.assertEqual(dup, [], dup)

    def test_ops_domain_seeded(self):
        codes = _codes()
        ops = {c: e for c, e in codes.items() if c.startswith("OPS-")}
        self.assertEqual(sorted(ops), [
            "OPS-A1A", "OPS-A1B", "OPS-B1A", "OPS-B1B", "OPS-C1A",
            "OPS-C1B", "OPS-D1A", "OPS-D1B", "OPS-E1A"])
        for e in ops.values():
            self.assertEqual(e["status"], "active")
            self.assertEqual(e["provenance"], ["corpus"])
            self.assertIn(e["default_severity"],
                          {"CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"})

    def test_acc_domain_seeded(self):
        codes = _codes()
        acc = sorted(c for c in codes if c.startswith("ACC-"))
        self.assertEqual(acc, ["ACC-A1A", "ACC-A1B", "ACC-A2A", "ACC-A2B",  # A2* + B1C: 0.7.0 gap codes
                               "ACC-B1A", "ACC-B1B", "ACC-B1C",
                               "ACC-C1A", "ACC-D1A", "ACC-E1A", "ACC-F1A"])
        self.assertEqual(codes["ACC-A1A"]["default_severity"], "HIGH")

    def test_lng_domain_seeded(self):
        codes = _codes()
        lng = sorted(c for c in codes if c.startswith("LNG-"))
        self.assertEqual(lng, ["LNG-A1A", "LNG-A1B", "LNG-B1A", "LNG-B1B",
                               "LNG-C1A", "LNG-D1A", "LNG-D2A",  # D2A: 0.7.0 gap code
                               "LNG-E1A", "LNG-F1A"])
        self.assertEqual(codes["LNG-E1A"].get("cwe"), ["CWE-176"])

    def test_new_cross_domain_see_also_reciprocal(self):
        codes = _codes()

        def sa(c):
            return set(codes[c].get("see_also") or [])
        # confirmed edges
        self.assertIn("SEC-F2A", sa("OPS-A1A"))
        self.assertIn("OPS-A1A", sa("SEC-F2A"))
        self.assertIn("COD-B2C", sa("OPS-E1A"))
        self.assertIn("OPS-E1A", sa("COD-B2C"))
        # every see_also target on a new code must be a real code
        for c in [k for k in codes if k[:3] in ("OPS", "ACC", "LNG")]:
            for t in (codes[c].get("see_also") or []):
                self.assertIn(t, codes, f"{c} see_also {t} missing")

    def test_active_domains_are_ten(self):
        # Aggregate bundle-level stability guard: the domain set derived from
        # the real code ids is exactly the 10-domain 0.3.0 roster, no more
        # (accidental new domain) and no fewer (a domain silently dropped).
        codes = _codes()
        doms = {c.split("-")[0] for c in codes}
        self.assertEqual(doms, {"SEC", "COD", "ARC", "TST", "QAL", "AGT",
                                "DAT", "OPS", "ACC", "LNG"})

    def test_new_domain_codes_carry_criteria(self):
        # 0.3.1 criteria pass: every OPS/ACC/LNG code carries a non-empty
        # `criteria` disambiguation block (positive qualification + nearest-
        # neighbor exclusion), so the three seeded domains are fully covered.
        codes = _codes()
        missing = [c for c, e in codes.items()
                   if c.split("-")[0] in ("OPS", "ACC", "LNG")
                   and not (e.get("criteria") or "").strip()]
        self.assertEqual(missing, [], f"new-domain codes lacking criteria: {missing}")

    def test_0_4_0_proof_backed_sec_gaps(self):
        # 0.4.0: two ground-truth SEC codes from BursarBuddy — provenance
        # `proof-backed`, each carrying its executable proof as an example and a
        # criteria boundary; object-level <-> function-level authz is reciprocal.
        codes = _codes()
        for c in ("SEC-C1F", "SEC-C2C"):
            self.assertIn(c, codes, c)
            self.assertEqual(codes[c]["provenance"], ["proof-backed"], c)
            self.assertTrue(codes[c].get("examples"), f"{c} must carry the proof example")
            self.assertTrue((codes[c].get("criteria") or "").strip(), f"{c} needs criteria")
        self.assertIn("SEC-C1F", codes["SEC-C1C"].get("see_also", []))
        self.assertIn("SEC-C1C", codes["SEC-C1F"].get("see_also", []))

    def test_ops_acc_lng_area_category_names_match_plan(self):
        # Per-domain areas/categories structural guard for the three newly
        # seeded domains — not covered by test_{ops,acc,lng}_domain_seeded,
        # which check entries/status/provenance/severity but not the areas
        # header. Names must match the plan's File Structure verbatim.
        docs = _real_docs()
        expected = {
            "ops.yml": {
                "A": ("resilience", "external-call-resilience"),
                "B": ("lifecycle", "startup-and-shutdown"),
                "C": ("deployment-config", "startup-configuration"),
                "D": ("resource-limits", "resource-bounds"),
                "E": ("observability", "failure-visibility"),
            },
            "acc.yml": {
                "A": ("semantics", "accessible-names"),
                "B": ("keyboard", "keyboard-operability"),
                "C": ("forms", "form-labeling"),
                "D": ("live-regions", "dynamic-announcements"),
                "E": ("contrast", "perceivable-distinction"),
                "F": ("motion", "motion-preferences"),
            },
            "lng.yml": {
                "A": ("externalization", "string-externalization"),
                "B": ("locale-formatting", "locale-aware-formatting"),
                "C": ("grammar", "translation-composition"),
                "D": ("key-drift", "key-management"),
                "E": ("encoding", "text-encoding"),
                "F": ("directionality", "directionality"),
            },
        }
        # 0.7.0 gap codes added a second category to two seeded areas;
        # every other area keeps exactly its plan category.
        added = {
            ("acc.yml", "A"): {"2": "state-and-semantics-fidelity"},
            ("lng.yml", "D"): {"2": "catalog-value-integrity"},
        }
        for fn, areas in expected.items():
            actual = docs[fn]["areas"]
            self.assertEqual(set(actual), set(areas), fn)
            for letter, (area_name, cat_name) in areas.items():
                self.assertEqual(actual[letter]["name"], area_name,
                                 f"{fn} area {letter}")
                want = {"1": cat_name, **added.get((fn, letter), {})}
                got = {str(k): v for k, v in actual[letter]["categories"].items()}
                self.assertEqual(got, want, f"{fn} area {letter} categories")


class TestValidateSyntheticErrors(unittest.TestCase):
    def _base_doc(self):
        return {"x.yml": {
            "domain": "SEC", "name": "security",
            "areas": {"A": {"name": "a", "categories": {"1": "c"}}},
            "entries": {"SEC-A1A": {
                "name": "ok-entry", "default_severity": "LOW",
                "status": "active", "provenance": ["corpus"]}}}}

    def _errs(self, docs):
        return validate.validate_schema(docs)[0]

    def test_clean_base(self):
        self.assertEqual(self._errs(self._base_doc()), [])

    def test_bad_grammar_and_wrong_domain(self):
        d = self._base_doc()
        d["x.yml"]["entries"]["SEC-11A"] = d["x.yml"]["entries"]["SEC-A1A"]
        d["x.yml"]["entries"]["COD-A1A"] = dict(
            d["x.yml"]["entries"]["SEC-A1A"], name="other-entry")
        errs = self._errs(d)
        self.assertTrue(any("grammar" in e for e in errs), errs)
        self.assertTrue(any("!= file domain" in e for e in errs), errs)

    def test_unknown_area_and_category(self):
        d = self._base_doc()
        d["x.yml"]["entries"]["SEC-B1A"] = dict(
            d["x.yml"]["entries"]["SEC-A1A"], name="b-entry")
        d["x.yml"]["entries"]["SEC-A2A"] = dict(
            d["x.yml"]["entries"]["SEC-A1A"], name="a2-entry")
        errs = self._errs(d)
        self.assertTrue(any("area B not in areas header" in e for e in errs), errs)
        self.assertTrue(any("category 2 not under area A" in e for e in errs), errs)

    def test_enum_and_provenance_and_deprecation(self):
        d = self._base_doc()
        e = d["x.yml"]["entries"]["SEC-A1A"]
        e.update(default_severity="SEVERE", status="retired", provenance=[],
                 name="Bad Name")
        errs = self._errs(d)
        for frag in ("default_severity", "status", "provenance", "kebab-case"):
            self.assertTrue(any(frag in x for x in errs), (frag, errs))

    def test_deprecated_requires_existing_superseded_by(self):
        d = self._base_doc()
        d["x.yml"]["entries"]["SEC-A1A"].update(status="deprecated")
        errs = self._errs(d)
        self.assertTrue(any("without superseded_by" in e for e in errs), errs)
        d["x.yml"]["entries"]["SEC-A1A"].update(superseded_by="SEC-A9Z")
        errs = self._errs(d)
        self.assertTrue(any("does not exist" in e for e in errs), errs)

    def test_same_domain_duplicate_name_is_error(self):
        d = self._base_doc()
        d["x.yml"]["entries"]["SEC-A1B"] = dict(
            d["x.yml"]["entries"]["SEC-A1A"])  # same name, same domain
        errs = self._errs(d)
        self.assertTrue(any("used by" in e for e in errs), errs)

    def test_see_also_target_must_exist(self):
        d = self._base_doc()
        d["x.yml"]["entries"]["SEC-A1A"]["see_also"] = ["SEC-Z9Z"]
        self.assertTrue(any("see_also" in e and "does not exist" in e
                            for e in self._errs(d)), self._errs(d))

    def test_duplicate_domain_file_is_error(self):
        d = self._base_doc()
        d["y.yml"] = dict(d["x.yml"])  # second file, same domain SEC
        self.assertTrue(any("declared by" in e for e in self._errs(d)),
                        self._errs(d))

    def test_provenance_vocabulary(self):
        d = self._base_doc()
        d["x.yml"]["entries"]["SEC-A1A"]["provenance"] = ["corpus"]
        self.assertEqual(self._errs(d), [])
        d["x.yml"]["entries"]["SEC-A1A"]["provenance"] = ["coderabbit"]
        self.assertTrue(any("provenance" in e and "vocabulary" in e
                            for e in self._errs(d)), self._errs(d))

    def test_proof_backed_in_vocab_and_requires_examples(self):
        self.assertIn("proof-backed", validate.PROVENANCE_VOCAB)
        d = self._base_doc()
        e = d["x.yml"]["entries"]["SEC-A1A"]
        e["provenance"] = ["proof-backed"]
        e.pop("examples", None)
        self.assertTrue(any("proof-backed" in x and "example" in x
                            for x in self._errs(d)),
                        "proof-backed without an example must error")
        e["examples"] = ["planted BB-0002; proof proofs/test_bb_0002_profile_idor.py"]
        self.assertFalse(any("proof-backed" in x for x in self._errs(d)),
                         "proof-backed WITH a proof example must pass")

    def test_automated_by_shape(self):
        d = self._base_doc()
        e = d["x.yml"]["entries"]["SEC-A1A"]
        e["automated_by"] = ["ruff:B006", "eslint:@typescript-eslint/no-explicit-any"]
        self.assertEqual(self._errs(d), [])
        for bad in ("ruff B006", ":B006", "ruff:", 123):
            e["automated_by"] = [bad]
            self.assertTrue(any("automated_by" in x for x in self._errs(d)), bad)


class TestGovernanceDocs(unittest.TestCase):
    def test_domain_banners_not_falsely_ratified(self):
        for f in glob.glob(os.path.join(ROOT, "domains", "*.yml")):
            first = open(f, encoding="utf-8").readline()
            self.assertNotIn("RATIFIED", first, f)
            # "incubating" was retired in 0.4.1 in favour of the lifecycle ladder
            self.assertNotIn("INCUBATING", first, f)
            self.assertIn("PRE-1.0", first, f)
            self.assertIn("RATIFICATION.md", first, f)

    def test_schema_lists_all_active_and_incubating_domains(self):
        # 0.3.0: OPS/ACC/LNG activated — the roster is 10 active, 0 declared-
        # not-seeded. The old "Incubating (declared, not yet seeded):" clause
        # is gone (see test_schema_activates_ten_domains_and_has_routing_note).
        schema = open(os.path.join(ROOT, "SCHEMA.md"), encoding="utf-8").read()
        self.assertIn("Active set:", schema)
        self.assertNotIn("Incubating (declared, not yet seeded):", schema)
        for dom in ("SEC", "COD", "ARC", "TST", "QAL", "AGT", "DAT",
                    "OPS", "ACC", "LNG"):
            self.assertIn(f"`{dom}`", schema, dom)

    def test_schema_carries_r2_severity_rubric(self):
        schema = open(os.path.join(ROOT, "SCHEMA.md"), encoding="utf-8").read()
        self.assertIn("exploitable now, data loss, silently wrong results at scale, "
                      "or a user blocked from completing a task", schema)  # 0.7.0 blocking clause

    def test_renamed_incubating_domains_everywhere(self):
        for name in ("CHARTER.md", "CHANGELOG.md", "RATIFICATION.md", "SCHEMA.md"):
            text = open(os.path.join(ROOT, name), encoding="utf-8").read()
            self.assertNotIn("A11Y", text, name)
            self.assertNotIn("I18N", text, name)

    def test_schema_activates_ten_domains_and_has_routing_note(self):
        schema = open(os.path.join(ROOT, "SCHEMA.md"), encoding="utf-8").read()
        self.assertNotIn("Incubating (declared, not yet seeded)", schema)
        self.assertIn("Domain routing for overlapping hazards", schema)
        for rule in ("external", "systemic", "fail-open", "error-swallow",
                     "assistive", "locale"):
            self.assertIn(rule, schema.lower())

    def test_charter_reflects_ops_acc_lng_activation(self):
        # CHARTER<->active parity guard: OPS/ACC/LNG are seeded and active
        # (0.3.0) — the charter must not still call them "not yet seeded".
        charter = open(os.path.join(ROOT, "CHARTER.md"), encoding="utf-8").read()
        self.assertNotIn("not yet seeded", charter)
        for dom in ("OPS", "ACC", "LNG"):
            self.assertIn(f"`{dom}`", charter, dom)


class TestStabilityContract(unittest.TestCase):
    def _baseline(self, tmp, entries):
        path = os.path.join(tmp, "base.json")
        with open(path, "w") as fh:
            json.dump({"domains": {"SEC": {"entries": entries}}}, fh)
        return path

    def test_gone_and_renamed_codes_fail(self):
        cur = {"SEC-A1A": {"name": "kept-entry"},
               "SEC-A1B": {"name": "renamed-now"}}
        with tempfile.TemporaryDirectory() as tmp:
            base = self._baseline(tmp, {
                "SEC-A1A": {"name": "kept-entry"},
                "SEC-A1B": {"name": "original-name"},
                "SEC-A1C": {"name": "vanished-entry"}})
            errs = validate.validate_stability(cur, base)
        self.assertEqual(len(errs), 2)
        self.assertTrue(any("GONE" in e for e in errs), errs)
        self.assertTrue(any("renamed" in e for e in errs), errs)

    def test_deprecation_is_sanctioned(self):
        cur = {"SEC-A1A": {"name": "kept-entry", "status": "deprecated",
                           "superseded_by": "SEC-A1B"},
               "SEC-A1B": {"name": "new-entry"}}
        with tempfile.TemporaryDirectory() as tmp:
            base = self._baseline(tmp, {"SEC-A1A": {"name": "kept-entry"}})
            self.assertEqual(validate.validate_stability(cur, base), [])


class TestBundleBuild(unittest.TestCase):
    def test_build_is_deterministic_and_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            out1, out2 = os.path.join(tmp, "b1"), os.path.join(tmp, "b2")
            for out in (out1, out2):
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    rc = build_bundle.main(["--version", "0.0.0-test",
                                            "--domains-dir",
                                            os.path.join(ROOT, "domains"),
                                            "--out", out])
                self.assertEqual(rc, 0)
            for fn in os.listdir(out1):
                with open(os.path.join(out1, fn), "rb") as f1, \
                        open(os.path.join(out2, fn), "rb") as f2:
                    self.assertEqual(f1.read(), f2.read(), fn)
            bundle = json.load(open(os.path.join(out1, "ocrdb-0.0.0-test.json")))
            n = sum(len(d["entries"]) for d in bundle["domains"].values())
            self.assertEqual(n, 457)
            self.assertEqual(bundle["license"], "CC BY-SA 4.0")

    def test_sarif_taxa_match_entries_and_levels(self):
        docs = _real_docs()
        bundle = build_bundle.build_bundle(docs, "0.0.0-test")
        sarif = build_bundle.build_sarif(bundle)
        taxa = sarif["runs"][0]["taxonomies"][0]["taxa"]
        self.assertEqual(len(taxa), 457)
        by_id = {t["id"]: t for t in taxa}
        # SEC-A3A is CRITICAL -> error; QAL-B2A is LOW -> note
        self.assertEqual(by_id["SEC-A3A"]["defaultConfiguration"]["level"], "error")
        self.assertEqual(by_id["QAL-B2A"]["defaultConfiguration"]["level"], "note")

    def test_menus_gate_c_form(self):
        bundle = build_bundle.build_bundle(_real_docs(), "0.0.0-test")
        menus = build_bundle.build_menus(bundle)
        self.assertIn("# MENU SEC (security)", menus)
        self.assertIn("SEC-A3A sql-injection-via-string-concatenation (CRITICAL)",
                      menus)
        # criteria/definition text never leaks into menus (Gate C)
        self.assertNotIn("qualifies when", menus)

    def test_menus_exclude_deprecated(self):
        docs = copy.deepcopy(_real_docs())
        for doc in docs.values():
            if doc["domain"] == "SEC":
                doc["entries"]["SEC-A3A"].update(status="deprecated",
                                                 superseded_by="SEC-A1B")
        bundle = build_bundle.build_bundle(docs, "0.0.0-test")
        menus = build_bundle.build_menus(bundle)
        # no menu entry line; guide lines may still name the code in prose
        self.assertFalse([ln for ln in menus.splitlines() if ln.startswith("SEC-A3A ")])

    def test_build_aborts_on_schema_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            dom_dir = os.path.join(tmp, "domains")
            os.makedirs(dom_dir)
            with open(os.path.join(dom_dir, "bad.yml"), "w") as fh:
                fh.write("domain: SEC\nname: security\nareas: {}\n"
                         "entries:\n  SEC-A1A: {name: x, default_severity: NOPE,"
                         " status: active, provenance: [c]}\n")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                # enforce_release_root=False: this test deliberately builds a
                # synthetic catalog to prove schema errors abort the build; the
                # release-root pin (its own test) would otherwise refuse the tmp dir
                rc = build_bundle.main(["--version", "0.0.0-test",
                                        "--domains-dir", dom_dir,
                                        "--out", os.path.join(tmp, "out")],
                                       enforce_release_root=False)
            self.assertEqual(rc, 1)
            self.assertFalse(os.path.exists(os.path.join(tmp, "out")))

    def test_0_3_0_bundle_is_365_plus_25(self):
        import json
        base = json.load(open(os.path.join(ROOT, "build/ocrdb-0.2.1.json")))
        new = json.load(open(os.path.join(ROOT, "build/ocrdb-0.3.0.json")))
        b = _entries_map(base); n = _entries_map(new)  # {code: {name, default_severity}}
        self.assertEqual(len(n), 390)
        self.assertEqual(len(n) - len(b), 25)
        for code, e in b.items():  # the 365 must not drift
            self.assertEqual(n[code]["name"], e["name"], code)
            self.assertEqual(n[code]["default_severity"], e["default_severity"], code)

    def test_no_area_or_category_name_drift_vs_release(self):
        # Companion to the entry-level no-drift guard above: the pre-existing
        # domains' area and category *display names* must also be byte-identical
        # to the 0.2.1 release. A rename there is real drift the entry-name
        # check misses (bundle stores areas[L].name + areas[L].categories[d]).
        import json
        base = json.load(open(os.path.join(ROOT, "build/ocrdb-0.2.1.json")))
        new = json.load(open(os.path.join(ROOT, "build/ocrdb-0.3.0.json")))
        for dom, d in base["domains"].items():  # the 7 pre-existing domains
            self.assertEqual(new["domains"][dom]["name"], d["name"], dom)
            self.assertEqual(new["domains"][dom]["areas"], d["areas"], dom)


class TestValidateCli(unittest.TestCase):
    def test_cli_passes_on_real_draft(self):
        # B603: argv is fixed and trusted (sys.executable + in-repo paths only)
        proc = subprocess.run(  # nosec B603
            [sys.executable, os.path.join(ROOT, "tools", "validate.py"),
             "--domains-dir", os.path.join(ROOT, "domains")],
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("457 entries", proc.stdout)


class TestBundleSchemaVersion(unittest.TestCase):
    def test_bundle_carries_schema_version(self):
        bundle = build_bundle.build_bundle(_real_docs(), "0.0.0-test")
        self.assertEqual(bundle["schema_version"], "1.0")
        # distinct from the catalog version
        self.assertEqual(bundle["version"], "0.0.0-test")

    def test_committed_020_bundle_has_schema_version(self):
        b = json.load(open(os.path.join(ROOT, "build", "ocrdb-0.2.0.json")))
        self.assertEqual(b["schema_version"], "1.0")
        self.assertEqual(b["version"], "0.2.0")


class TestFallbackGrammar(unittest.TestCase):
    def test_fallback_recognizes_all_domains(self):
        for dom in ("SEC", "COD", "ARC", "TST", "QAL", "AGT", "DAT",
                    "OPS", "ACC", "LNG"):
            self.assertTrue(validate.is_fallback_code(f"{dom}-X0X"), dom)

    def test_fallback_rejects_non_sentinels(self):
        for bad in ("SEC-A1A", "SEC-X1X", "SEC-X0A", "ZZZ-X0X", "SEC-X0X-EXTRA"):
            self.assertFalse(validate.is_fallback_code(bad), bad)

    def test_real_code_and_sentinel_are_disjoint(self):
        # A real entry code never matches the fallback grammar, and X0X never
        # matches the strict entry grammar.
        self.assertTrue(validate.CODE_RE.match("SEC-A2D"))
        self.assertIsNone(validate.CODE_RE.match("SEC-X0X"))
        self.assertFalse(validate.is_fallback_code("SEC-A2D"))


class TestCatalog(unittest.TestCase):
    def _bundle(self, tmp):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            build_bundle.main(["--version", "0.0.0-test",
                               "--domains-dir", os.path.join(ROOT, "domains"),
                               "--out", tmp])
        return os.path.join(tmp, "ocrdb-0.0.0-test.json")

    def test_catalog_views_are_complete_and_deterministic(self):
        import build_catalog, json
        with tempfile.TemporaryDirectory() as tmp:
            bundle = self._bundle(tmp)
            a, b = os.path.join(tmp, "a"), os.path.join(tmp, "b")
            os.makedirs(a); os.makedirs(b)
            for d in (a, b):
                with redirect_stdout(io.StringIO()):
                    build_catalog.main(["--bundle", bundle, "--out", d, "--html-out", d])
            md = open(os.path.join(a, "CATALOG.md"), encoding="utf-8").read()
            html = open(os.path.join(a, "ocrdb-0.0.0-test.html"), encoding="utf-8").read()
            codes = [c for dom in json.load(open(bundle))["domains"].values()
                     for c in dom["entries"]]
            self.assertEqual(len(codes), 457)
            for c in codes:
                self.assertIn(c, md, c)
                self.assertIn(c, html, c)
            # byte-identical re-run
            self.assertEqual(open(os.path.join(a, "CATALOG.md"), "rb").read(),
                             open(os.path.join(b, "CATALOG.md"), "rb").read())
            self.assertEqual(open(os.path.join(a, "ocrdb-0.0.0-test.html"), "rb").read(),
                             open(os.path.join(b, "ocrdb-0.0.0-test.html"), "rb").read())

    def test_html_is_self_contained(self):
        import build_catalog
        with tempfile.TemporaryDirectory() as tmp:
            bundle = self._bundle(tmp)
            with redirect_stdout(io.StringIO()):
                build_catalog.main(["--bundle", bundle, "--out", tmp, "--html-out", tmp])
            html = open(os.path.join(tmp, "ocrdb-0.0.0-test.html"), encoding="utf-8").read()
            for external in ("http://", "https://", "src=", "cdn"):
                self.assertNotIn(external, html.lower().replace("initial-scale", ""))

    def test_html_escapes_script_breakout_in_data(self):
        # A catalog field containing '</script>' must not break out of the
        # inline <script> DATA block: the sink escapes < > & as \\uXXXX so the
        # embedded JSON can never close the tag or inject markup (COD003/SEC-101).
        import build_catalog
        payload = "</script><img src=x onerror=alert(1)>"
        bundle = {
            "version": "0.0.0-test", "license": "test",
            "domains": {"SEC": {
                "name": "security",
                "areas": {"A": {"name": "injection", "categories": {"1": "cmd"}}},
                "entries": {"SEC-A1A": {
                    "name": "x-entry", "default_severity": "HIGH",
                    "examples": [payload],
                }},
            }},
        }
        out = build_catalog.build_html(bundle)
        # the raw breakout sequence never appears in the rendered page
        self.assertNotIn("</script><img", out)
        # only the template's own single closing </script> survives
        self.assertEqual(out.count("</script>"), 1)
        # the payload's '<' / '>' are neutralized as \\u003c / \\u003e
        self.assertIn("\\u003c/script\\u003e", out)
        # and the DATA still round-trips to the exact original value
        blob = out.split("const DATA=", 1)[1].split(";\nconst DOMAINS=", 1)[0]
        self.assertEqual(json.loads(blob)[0]["examples"], [payload])


class TestMigrationMap(unittest.TestCase):
    def _codes(self, name):
        b = json.load(open(os.path.join(ROOT, "build", name)))
        return {c for dom in b["domains"].values() for c in dom["entries"]}

    def _build(self):
        import build_migration
        return build_migration.build_migration(
            os.path.join(ROOT, "migrations", "0.1.0-to-0.2.0.md"),
            os.path.join(ROOT, "build", "ocrdb-0.1.0.json"),
            os.path.join(ROOT, "build", "ocrdb-0.2.0.json"),
            "0.1.0", "0.2.0")

    def test_24_mappings_header_and_crosscheck(self):
        m = self._build()
        self.assertEqual(m["schema_version"], "1.0")
        self.assertEqual(m["from_version"], "0.1.0")
        self.assertEqual(m["to_version"], "0.2.0")
        self.assertEqual(len(m["mappings"]), 24)
        old, new = self._codes("ocrdb-0.1.0.json"), self._codes("ocrdb-0.2.0.json")
        self.assertEqual({mp["old_code"] for mp in m["mappings"]}, old - new)
        for mp in m["mappings"]:
            self.assertNotIn(mp["old_code"], new)
            self.assertEqual(mp["disposition"],
                             "folded" if mp["survivors"] else "removed")
            for s in mp["survivors"]:
                self.assertIn(s, new)  # every survivor is a real 0.2.0 code

    def test_multi_survivor_rows_captured(self):
        m = {mp["old_code"]: mp["survivors"] for mp in self._build()["mappings"]}
        self.assertEqual(sorted(m["SEC-G1A"]), ["COD-C1A", "COD-C1B"])
        self.assertEqual(sorted(m["QAL-A1A"]), ["TST-C3B", "TST-C3C"])

    def test_see_also_annotation_not_captured_as_survivor(self):
        m = {mp["old_code"]: mp["survivors"] for mp in self._build()["mappings"]}
        self.assertEqual(m["QAL-F3A"], ["TST-C4B"])

    def test_committed_artifact_matches_generator(self):
        committed = json.load(
            open(os.path.join(ROOT, "build", "ocrdb-0.2.0-migration.json")))
        self.assertEqual(committed, self._build())

    def _synthetic(self, tmp, from_codes, to_codes, table_rows):
        # Minimal from/to bundles + a removals table, for exercising the
        # failing paths of build_migration's integrity guards.
        def bundle(name, codes):
            p = os.path.join(tmp, name)
            with open(p, "w", encoding="utf-8") as fh:
                json.dump({"domains": {"SEC": {"entries":
                          {c: {} for c in codes}}}}, fh)
            return p
        src = os.path.join(tmp, "removals.md")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write("| # | Removed | Survivor | Note |\n|---|---|---|---|\n")
            for r in table_rows:
                fh.write(r + "\n")
        return src, bundle("from.json", from_codes), bundle("to.json", to_codes)

    def test_crosscheck_fails_on_source_diff_mismatch(self):
        # Guard 1: the removed set (bundle diff) must equal the parsed source
        # set; a drift is a loud SystemExit, not a silently wrong artifact.
        import build_migration
        with tempfile.TemporaryDirectory() as tmp:
            src, frm, to = self._synthetic(
                tmp, {"SEC-A1A", "SEC-A1B"}, {"SEC-A1B"},
                ["| 1 | SEC-A2A | SEC-A1B | note |"])  # diff=SEC-A1A, source=SEC-A2A
            with self.assertRaises(SystemExit) as cm:
                build_migration.build_migration(src, frm, to, "0.1.0", "0.2.0")
            msg = str(cm.exception)
            self.assertIn("cross-check FAILED", msg)
            self.assertIn("SEC-A1A", msg)  # in-diff-not-source
            self.assertIn("SEC-A2A", msg)  # in-source-not-diff

    def test_survivor_must_be_real_to_version_code(self):
        # Guard 2: every survivor must exist in the to-version bundle.
        import build_migration
        with tempfile.TemporaryDirectory() as tmp:
            src, frm, to = self._synthetic(
                tmp, {"SEC-A1A", "SEC-A1B"}, {"SEC-A1B"},
                ["| 1 | SEC-A1A | SEC-Z9Z | note |"])  # survivor SEC-Z9Z absent from `to`
            with self.assertRaises(SystemExit) as cm:
                build_migration.build_migration(src, frm, to, "0.1.0", "0.2.0")
            msg = str(cm.exception)
            self.assertIn("SEC-Z9Z", msg)
            self.assertIn("is not a real 0.2.0 code", msg)


class TestNewValidateChecks(unittest.TestCase):
    def _two_entry_doc(self):
        return {"x.yml": {
            "domain": "SEC", "name": "security",
            "areas": {"A": {"name": "a", "categories": {"1": "c"}}},
            "entries": {
                "SEC-A1A": {"name": "e1", "default_severity": "LOW",
                            "status": "active", "provenance": ["corpus"]},
                "SEC-A1B": {"name": "e2", "default_severity": "LOW",
                            "status": "active", "provenance": ["corpus"]}}}}

    def test_real_catalog_passes_symmetry(self):
        errors, _, _ = validate.validate_schema(_real_docs())
        self.assertEqual(errors, [], errors)

    def test_see_also_must_be_reciprocal(self):
        d = self._two_entry_doc()
        d["x.yml"]["entries"]["SEC-A1A"]["see_also"] = ["SEC-A1B"]  # one-way
        errs = validate.validate_schema(d)[0]
        self.assertTrue(any("reciprocal" in e for e in errs), errs)
        # make it mutual -> clean
        d["x.yml"]["entries"]["SEC-A1B"]["see_also"] = ["SEC-A1A"]
        self.assertEqual(validate.validate_schema(d)[0], [])

    def test_domain_parity_clean_on_real_catalog(self):
        self.assertEqual(validate.domain_parity_errors(_real_docs()), [])

    def test_domain_parity_flags_missing_domain(self):
        docs = _real_docs()
        del docs["sec.yml"]  # a whole domain file vanished
        errs = validate.domain_parity_errors(docs)
        self.assertTrue(any("domain-list parity" in e and "SEC" in e
                            for e in errs), errs)

    def test_default_severity_drift_flagged(self):
        cur = {"SEC-A1A": {"name": "kept", "default_severity": "HIGH"}}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "base.json")
            with open(path, "w") as fh:
                json.dump({"domains": {"SEC": {"entries": {
                    "SEC-A1A": {"name": "kept", "default_severity": "LOW"}}}}}, fh)
            errs = validate.validate_stability(cur, path)
        self.assertTrue(any("default_severity" in e for e in errs), errs)


class TestOwaspCrosswalk(unittest.TestCase):
    """The `owasp` crosswalk shape (#50): known keys only, IDs in each edition's form."""

    def _errs(self, owasp):
        return validate.owasp_errors("SEC-A1A", {"owasp": owasp})

    def test_absent_is_clean(self):
        self.assertEqual(validate.owasp_errors("SEC-A1A", {}), [])

    def test_a_well_formed_crosswalk_is_clean(self):
        self.assertEqual(self._errs({"top10_2025": "A03", "asvs": ["v5.0.0-1.2.5"],
                                     "agentic_2026": ["ASI01", "ASI10"]}), [])

    def test_the_mapping_must_be_a_non_empty_mapping(self):
        for bad in ({}, [], "ASI01", None):
            self.assertTrue(any("non-empty mapping" in e for e in self._errs(bad)), bad)

    def test_an_unknown_key_is_refused(self):
        errs = self._errs({"agentic": ["ASI01"]})
        self.assertTrue(any("owasp key 'agentic'" in e for e in errs), errs)

    def test_agentic_ids_must_be_asi01_to_asi10(self):
        for bad in ("ASI00", "ASI11", "ASI1", "asi01", "LLM01", 1):
            errs = self._errs({"agentic_2026": [bad]})
            self.assertTrue(any("ASI01-ASI10" in e for e in errs), (bad, errs))

    def test_agentic_must_be_a_non_empty_list_without_repeats(self):
        for bad in ([], "ASI01", None):
            errs = self._errs({"agentic_2026": bad})
            self.assertTrue(any("non-empty list" in e for e in errs), (bad, errs))
        errs = self._errs({"agentic_2026": ["ASI02", "ASI02"]})
        self.assertTrue(any("repeats" in e for e in errs), errs)

    def test_top10_and_asvs_shapes(self):
        self.assertTrue(any("A01-A10" in e for e in self._errs({"top10_2025": "A11"})))
        self.assertTrue(any("A01-A10" in e for e in self._errs({"top10_2025": ["A03"]})))
        self.assertTrue(any("v<ver>" in e for e in self._errs({"asvs": ["3.2.1"]})))

    def test_the_agt_crosswalk_is_the_decided_one(self):
        # #50: each AGT code was decided, mapped or not. Unmapped codes have no
        # `owasp` key at all, so a later change to either set is a visible edit.
        _, _, codes = validate.validate_schema(_real_docs())
        agt = {c: (e.get("owasp") or {}).get("agentic_2026")
               for c, e in codes.items() if c.startswith("AGT-")}
        self.assertEqual(agt, {
            "AGT-A1A": ["ASI01"], "AGT-A1B": ["ASI01"],
            "AGT-B1A": None, "AGT-B1B": ["ASI02", "ASI09"],
            "AGT-B1C": ["ASI02"], "AGT-B1D": ["ASI02"],
            "AGT-C1A": None, "AGT-C1B": None, "AGT-C1C": None, "AGT-C1D": None,
            "AGT-D1A": None, "AGT-D1B": None, "AGT-D1C": None,
            "AGT-E1A": None, "AGT-E1B": ["ASI02"], "AGT-F1A": None})
        self.assertFalse(any("owasp" in e for c, e in codes.items()
                             if c.startswith("AGT-") and agt[c] is None))

    def test_the_asvs_crosswalk_is_the_decided_one(self):
        # #50 item 2: every SEC, DAT and OPS code was checked against ASVS 5.0.0
        # and only exact matches are listed. Every code not named here is a
        # decided UNMAPPED (the reasons are in the #50 item 2 pull request).
        _, _, codes = validate.validate_schema(_real_docs())
        asvs = {c: e["owasp"]["asvs"] for c, e in codes.items()
                if "asvs" in (e.get("owasp") or {})}
        self.assertEqual(asvs, {
            "DAT-D1B": ['v5.0.0-2.3.3'],
            "SEC-A1A": ['v5.0.0-1.2.5'],
            "SEC-A1B": ['v5.0.0-1.2.5'],
            "SEC-A2A": ['v5.0.0-1.3.2'],
            "SEC-A2B": ['v5.0.0-1.5.2'],
            "SEC-A3A": ['v5.0.0-1.2.4'],
            "SEC-A4A": ['v5.0.0-1.5.1'],
            "SEC-A4B": ['v5.0.0-1.5.1'],
            "SEC-A5A": ['v5.0.0-1.2.4', 'v5.0.0-1.2.6'],
            "SEC-B1B": ['v5.0.0-1.2.2'],
            "SEC-B1C": ['v5.0.0-1.2.1'],
            "SEC-B2A": ['v5.0.0-13.4.2'],
            "SEC-B2B": ['v5.0.0-16.2.5'],
            "SEC-B2D": ['v5.0.0-16.5.1'],
            "SEC-B3A": ['v5.0.0-13.3.1'],
            "SEC-B3C": ['v5.0.0-13.3.1'],
            "SEC-B4A": ['v5.0.0-16.2.5'],
            "SEC-B4C": ['v5.0.0-14.2.7'],
            "SEC-C1C": ['v5.0.0-8.2.1'],
            "SEC-C1F": ['v5.0.0-8.2.2'],
            "SEC-C2A": ['v5.0.0-6.3.1'],
            "SEC-C2C": ['v5.0.0-6.3.8'],
            "SEC-C2D": ['v5.0.0-6.5.1', 'v5.0.0-6.8.3'],
            "SEC-C2E": ['v5.0.0-13.2.1', 'v5.0.0-13.2.3'],
            "SEC-C3A": ['v5.0.0-11.5.1'],
            "SEC-C3B": ['v5.0.0-11.3.1', 'v5.0.0-11.3.2', 'v5.0.0-11.4.1', 'v5.0.0-11.4.2'],
            "SEC-C3C": ['v5.0.0-11.4.2', 'v5.0.0-11.4.3'],
            "SEC-C3D": ['v5.0.0-12.3.2'],
            "SEC-C3E": ['v5.0.0-12.3.1'],
            "SEC-C4C": ['v5.0.0-16.4.2'],
            "SEC-D1A": ['v5.0.0-5.3.2'],
            "SEC-D2A": ['v5.0.0-1.3.6'],
            "SEC-D2B": ['v5.0.0-1.3.6'],
            "SEC-F1A": ['v5.0.0-16.5.4'],
            "SEC-H1A": ['v5.0.0-7.2.4'],
            "SEC-H1B": ['v5.0.0-3.3.1', 'v5.0.0-3.3.2', 'v5.0.0-3.3.4'],
            "SEC-H1C": ['v5.0.0-7.3.1', 'v5.0.0-7.3.2', 'v5.0.0-7.4.1', 'v5.0.0-10.4.8'],
            "SEC-H2A": ['v5.0.0-3.5.1', 'v5.0.0-10.2.1'],
            "SEC-H2B": ['v5.0.0-3.4.2'],
            "SEC-H2C": ['v5.0.0-3.7.2'],
            "SEC-H2D": ['v5.0.0-3.4.6'],
            "SEC-H2E": ['v5.0.0-3.5.5'],
            "SEC-H3A": ['v5.0.0-9.1.2'],
            "SEC-H3B": ['v5.0.0-10.4.1'],
            "SEC-H3C": ['v5.0.0-9.2.1', 'v5.0.0-9.2.3'],
            "SEC-H3D": ['v5.0.0-6.8.1'],
            "SEC-H4A": ['v5.0.0-1.3.12'],
            "SEC-H4B": ['v5.0.0-5.2.1', 'v5.0.0-5.2.3'],
            "SEC-H4C": ['v5.0.0-4.1.3'],
        })
        self.assertTrue(all(i.startswith("v5.0.0-") for ids in asvs.values() for i in ids))

    def test_the_schema_walk_reports_it(self):
        d = TestValidateSyntheticErrors()._base_doc()
        d["x.yml"]["entries"]["SEC-A1A"]["owasp"] = {"agentic_2026": ["ASI11"]}
        errs = validate.validate_schema(d)[0]
        self.assertTrue(any("SEC-A1A" in e and "ASI01-ASI10" in e for e in errs), errs)


class TestIso5055Derivation(unittest.TestCase):
    """#50 item 3: `iso5055_measure` is derived from `cwe` through CISQ's list."""

    def setUp(self):
        self.lists = validate.iso5055_cwes()
        with open(validate.ISO5055_DATA, encoding="utf-8") as fh:
            self.data = json.load(fh)

    def _errs(self, **entry):
        return validate.iso5055_errors("SEC-A1A", entry, self.lists)

    def test_the_data_file_names_its_source(self):
        self.assertEqual(self.data["source"], "https://www.it-cisq.org/coding-rules/")
        self.assertEqual(self.data["source_notice"],
                         "Copyright © 2022, Object Management Group, Inc.")
        self.assertRegex(self.data["read"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIn("not a claim of ISO conformance", self.data["note"])

    def test_every_mitre_1305_parent_is_in_the_cisq_list(self):
        # The cross-check: a later CISQ edit that drops a parent MITRE still
        # lists is noticed here, not silently derived away.
        for m, view in self.data["cross_check"]["measures"].items():
            missing = set(view["members"]) - set(self.data["measures"][m])
            self.assertEqual(missing, set(), (m, view["category"]))

    def test_children_count_as_their_measure(self):
        self.assertEqual(validate.derived_iso5055(["CWE-78"], self.lists), ["security"])
        self.assertEqual(validate.derived_iso5055(["CWE-401"], self.lists),
                         ["security", "reliability", "performance-efficiency"])

    def test_no_tree_walking_beyond_the_list(self):
        # CWE-1427 (prompt injection) is a child of CWE-77 in the CWE tree, but
        # CISQ does not list it: exact ids only.
        self.assertEqual(validate.derived_iso5055(["CWE-1427"], self.lists), [])

    def test_a_matching_cwe_requires_the_measure(self):
        errs = self._errs(cwe=["CWE-89"])
        self.assertTrue(any("missing" in e and "security" in e for e in errs), errs)

    def test_a_measure_without_a_matching_cwe_is_refused(self):
        errs = self._errs(cwe=["CWE-1427"], iso5055_measure=["security"])
        self.assertTrue(any("remove the field" in e for e in errs), errs)
        errs = self._errs(iso5055_measure=["security"])
        self.assertTrue(any("remove the field" in e for e in errs), errs)

    def test_the_measure_must_be_exact_and_in_order(self):
        self.assertEqual(self._errs(cwe=["CWE-401"], iso5055_measure=[
            "security", "reliability", "performance-efficiency"]), [])
        self.assertTrue(self._errs(cwe=["CWE-401"], iso5055_measure=["security"]))
        self.assertTrue(self._errs(cwe=["CWE-401"], iso5055_measure=[
            "reliability", "security", "performance-efficiency"]))

    def test_the_vocabulary_is_enforced(self):
        for bad in (["efficiency"], ["Security"]):
            errs = self._errs(cwe=["CWE-89"], iso5055_measure=bad)
            self.assertTrue(any("not in" in e for e in errs), (bad, errs))
        for bad in ([], "security"):
            errs = self._errs(cwe=["CWE-89"], iso5055_measure=bad)
            self.assertTrue(any("non-empty list" in e for e in errs), (bad, errs))

    def test_an_empty_measure_is_refused_even_when_nothing_derives(self):
        errs = self._errs(cwe=["CWE-1427"], iso5055_measure=[])
        self.assertTrue(any("non-empty list" in e for e in errs), errs)

    def test_the_data_file_must_list_the_measures_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "iso.json")
            measures = dict(reversed(list(self.data["measures"].items())))
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(dict(self.data, measures=measures), fh)
            with self.assertRaisesRegex(ValueError, "measures must be"):
                validate.iso5055_cwes(path)

    def test_the_schema_walk_reports_a_missing_measure(self):
        # The drift check runs over every entry, not just when called directly.
        d = TestValidateSyntheticErrors()._base_doc()
        d["x.yml"]["entries"]["SEC-A1A"]["cwe"] = ["CWE-89"]
        errs = validate.validate_schema(d)[0]
        self.assertTrue(any("SEC-A1A" in e and "iso5055_measure missing" in e
                            for e in errs), errs)

    def test_the_catalog_derives_58_codes(self):
        _, _, codes = validate.validate_schema(_real_docs())
        carrying = {c for c, e in codes.items() if "iso5055_measure" in e}
        self.assertEqual(len(carrying), 58)


class TestWcag(unittest.TestCase):
    """#50 item 4a: `wcag` lists WCAG 2.2 success criteria by number."""

    def _errs(self, wcag):
        return validate.wcag_errors("ACC-A1A", {"wcag": wcag})

    def test_absent_is_clean(self):
        self.assertEqual(validate.wcag_errors("ACC-A1A", {}), [])

    def test_well_formed(self):
        self.assertEqual(self._errs(["1.1.1", "2.4.7", "4.1.2", "1.4.11"]), [])

    def test_malformed_numbers_are_refused(self):
        for bad in ("4.1", "5.1.1", "0.1.1", "4.1.2.1", "4.01.2", "SC 4.1.2", 4.1, None):
            self.assertTrue(any("success criterion" in e for e in self._errs([bad])), bad)

    def test_must_be_a_non_empty_list_without_repeats(self):
        for bad in ([], "4.1.2", None):
            self.assertTrue(any("non-empty list" in e for e in self._errs(bad)), bad)
        self.assertTrue(any("repeats" in e for e in self._errs(["4.1.2", "4.1.2"])))

    def test_the_acc_crosswalk_is_the_decided_one(self):
        # Each list is exactly what the code's own text cites as violated,
        # checked against WCAG 2.2 (W3C Recommendation, 2024-12-12).
        _, _, codes = validate.validate_schema(_real_docs())
        acc = {c: e.get("wcag") for c, e in codes.items() if c.startswith("ACC-")}
        self.assertEqual(acc, {
            "ACC-A1A": ["4.1.2"], "ACC-A1B": ["1.1.1"], "ACC-A2A": ["4.1.2"],
            "ACC-A2B": None, "ACC-B1A": ["2.1.1", "4.1.2"], "ACC-B1B": ["2.4.7"],
            "ACC-B1C": ["2.1.1"], "ACC-C1A": ["1.3.1", "3.3.2", "4.1.2"],
            "ACC-D1A": ["4.1.3"], "ACC-E1A": ["1.4.1"], "ACC-F1A": ["2.3.3"]})

    def test_the_schema_walk_reports_it(self):
        d = TestValidateSyntheticErrors()._base_doc()
        d["x.yml"]["entries"]["SEC-A1A"]["wcag"] = ["9.9.9"]
        errs = validate.validate_schema(d)[0]
        self.assertTrue(any("SEC-A1A" in e and "success criterion" in e for e in errs), errs)


class TestStandardsCheck(unittest.TestCase):
    """#50 item 4: README.md and CHANGELOG.md name only crosswalks some code carries."""

    def setUp(self):
        import check_standards
        self.cs = check_standards

    def _named(self, text):
        flat, _lines = self.cs.collapsed(text)
        return [name for name, rx, _ in self.cs.REGISTRY if rx.search(flat)]

    def _report(self, text, codes=None):
        return [(n, name) for _fn, n, name, _f in self.cs.problems(
            {"README.md": text}, codes or {})]

    def test_the_registry_is_pinned(self):
        self.assertEqual([(n, ".".join(p)) for n, _, p in self.cs.REGISTRY], [
            ("CWE", "cwe"), ("OWASP ASVS", "owasp.asvs"),
            ("OWASP Top 10 for Agentic Applications", "owasp.agentic_2026"),
            ("OWASP Top 10:2025", "owasp.top10_2025"),
            ("ISO/IEC 5055", "iso5055_measure"), ("WCAG", "wcag")])

    def test_top10_and_agentic_never_match_each_other(self):
        agentic = "the OWASP Top 10 for Agentic Applications for 2026"
        self.assertEqual(self._named(agentic), ["OWASP Top 10 for Agentic Applications"])
        for top10 in ("the OWASP Top 10:2025 field", "OWASP Top 10 categories",
                      "Top 10:2025 A03"):
            self.assertEqual(self._named(top10), ["OWASP Top 10:2025"], top10)

    def test_a_capital_for_is_still_the_agentic_list(self):
        self.assertEqual(self._named("OWASP Top 10 For Agentic Applications"),
                         ["OWASP Top 10 for Agentic Applications"])

    def test_a_name_wrapped_across_lines_is_found_on_its_first_line(self):
        self.assertEqual(self._report("intro\nthe OWASP Top 10\nfor Agentic Applications\n"),
                         [(2, "OWASP Top 10 for Agentic Applications")])
        self.assertEqual(self._report("x\nTop 10 for Agentic\n  Applications here\n"),
                         [(2, "OWASP Top 10 for Agentic Applications")])
        self.assertEqual(self._report("a\nb ISO/IEC\n5055 c\n"), [(2, "ISO/IEC 5055")])

    def test_spelled_out_names(self):
        self.assertEqual(self._named("the Application Security Verification Standard"),
                         ["OWASP ASVS"])
        self.assertEqual(self._named("Web Content Accessibility Guidelines 2.2"), ["WCAG"])
        self.assertEqual(self._named("ISO5055"), ["ISO/IEC 5055"])

    def test_a_nested_field_is_read_to_its_last_key(self):
        # `owasp.asvs` is carried; `owasp.top10_2025` is not, though both sit
        # under `owasp`: the lookup must reach the last key.
        codes = {"SEC-A1A": {"status": "active", "owasp": {"asvs": ["v5.0.0-1.2.5"]}}}
        self.assertEqual(self._report("OWASP Top 10:2025 and ASVS\n", codes),
                         [(1, "OWASP Top 10:2025")])

    def test_main_exits_1_on_a_planted_mention_and_0_when_clean(self):
        entry = ("domain: ACC\nname: accessibility\nareas:\n  A:\n    name: a\n"
                 "    categories:\n      1: c\nentries:\n  ACC-A1A:\n    name: e\n"
                 "    default_severity: LOW\n    status: active\n"
                 "    provenance: [corpus]\n    wcag: ['4.1.2']\n")
        for readme, want in (("Cites WCAG only.\n", 0), ("Cites WCAG and\nCWE.\n", 1)):
            with tempfile.TemporaryDirectory() as tmp:
                os.makedirs(os.path.join(tmp, "domains"))
                with open(os.path.join(tmp, "domains", "acc.yml"), "w") as fh:
                    fh.write(entry)
                for fn, text in (("README.md", readme), ("CHANGELOG.md", "# Changelog\n")):
                    with open(os.path.join(tmp, fn), "w") as fh:
                        fh.write(text)
                with contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(self.cs.main([], root=tmp), want, readme)
                if want:
                    self.assertIn("README.md:2: names CWE", err.getvalue())

    def test_iso5055_spellings(self):
        for line in ("ISO-5055 measures", "ISO/IEC 5055:2021", "ISO 5055"):
            self.assertEqual(self._named(line), ["ISO/IEC 5055"], line)
        self.assertEqual(self._named("ISO/IEC 25010"), [])

    def test_reference_only_standards_are_not_crosswalks(self):
        self.assertEqual(self._named(
            "OpenSSF, 12-Factor, SRE, Unicode, GDPR and SARIF are cited"), [])

    def test_a_named_but_uncarried_standard_is_reported(self):
        codes = {"ACC-A1A": {"status": "active", "wcag": ["4.1.2"]},
                 "SEC-A1A": {"status": "deprecated", "cwe": ["CWE-78"]}}
        found = self.cs.problems({"README.md": "x\nCWE and WCAG\n"}, codes)
        self.assertEqual(found, [("README.md", 2, "CWE", "cwe")])

    def test_the_real_docs_name_only_carried_standards(self):
        texts = {}
        for fn in self.cs.DOCS:
            with open(os.path.join(ROOT, fn), encoding="utf-8") as fh:
                texts[fn] = fh.read()
        _, _, codes = validate.validate_schema(_real_docs())
        self.assertEqual(self.cs.problems(texts, codes), [])


class TestDatExpansion(unittest.TestCase):
    def _dat(self):
        import validate
        docs = validate.load_domains(os.path.join(ROOT, "domains"))
        return docs["dat.yml"]["entries"]

    def test_new_codes_present_and_corpus(self):
        e = self._dat()
        new = ["DAT-F1A", "DAT-F1B", "DAT-F1C", "DAT-F2A", "DAT-F2B",
               "DAT-B1E", "DAT-B1F", "DAT-E1D"]
        for c in new:
            self.assertIn(c, e, c)
            self.assertIn("corpus", e[c]["provenance"], c)
            self.assertTrue(e[c].get("examples"), f"{c} needs >=1 example")

    def test_area_f_declared(self):
        import validate
        d = validate.load_domains(os.path.join(ROOT, "domains"))["dat.yml"]
        self.assertIn("F", d["areas"])
        self.assertEqual(d["areas"]["F"]["name"], "durable-file-and-local-state")

    def test_area_a_backfilled_from_corpus(self):
        e = self._dat()
        grounded = ["DAT-A1B", "DAT-A1C", "DAT-A1D"]
        for c in grounded:
            self.assertIn("corpus", e[c]["provenance"], c)
            self.assertTrue(e[c].get("examples"), f"{c} needs >=1 example")

    def test_area_b_backfilled_from_corpus(self):
        e = self._dat()
        grounded = ["DAT-B1A", "DAT-B1B", "DAT-B1C", "DAT-B1D"]
        for c in grounded:
            self.assertIn("corpus", e[c]["provenance"], c)
            self.assertTrue(e[c].get("examples"), f"{c} needs >=1 example")

    def test_area_c_backfilled_from_corpus(self):
        e = self._dat()
        grounded = ["DAT-C1A", "DAT-C1B", "DAT-C1C", "DAT-C1D"]
        for c in grounded:
            self.assertIn("corpus", e[c]["provenance"], c)
            self.assertTrue(e[c].get("examples"), f"{c} needs >=1 example")

    def test_areas_d_e_backfilled_from_corpus(self):
        e = self._dat()
        grounded = ["DAT-D1B", "DAT-D1C", "DAT-D1D",
                    "DAT-E1A", "DAT-E1B", "DAT-E1C"]
        for c in grounded:
            self.assertIn("corpus", e[c]["provenance"], c)
            self.assertTrue(e[c].get("examples"), f"{c} needs >=1 example")


class TestPriorArtBudget(unittest.TestCase):
    def test_ungrounded_prior_art_over_25pct_flags(self):
        # 4 entries in a domain, 2 ungrounded prior-art (50%) -> over budget
        codes = {
            "SEC-A1A": {"provenance": ["prior-art"]},
            "SEC-A1B": {"provenance": ["prior-art", "gap-review"]},
            "SEC-A1C": {"provenance": ["prior-art", "corpus"]},   # grounded, excluded
            "SEC-A1D": {"provenance": ["corpus"]},                 # not prior-art
        }
        issues = validate.prior_art_budget_issues(codes)
        self.assertTrue(any("SEC" in i and "budget" in i for i in issues), issues)

    def test_grounded_prior_art_within_budget(self):
        codes = {f"SEC-A1{c}": {"provenance": ["prior-art", "corpus"]}
                 for c in "ABCD"}
        self.assertEqual(validate.prior_art_budget_issues(codes), [])

    def test_real_catalog_dat_within_budget_after_backfill(self):
        import validate
        docs = validate.load_domains(os.path.join(ROOT, "domains"))
        _, _, all_codes = validate.validate_schema(docs)
        issues = validate.prior_art_budget_issues(all_codes)
        self.assertFalse(any("DAT" in i for i in issues), issues)


class TestDispositionVocab(unittest.TestCase):
    def _schema_terms(self, header):
        import re
        text = open(os.path.join(ROOT, "SCHEMA.md"), encoding="utf-8").read()
        start = text.index(header)
        rest = text[start + len(header):]
        m = re.search(r"\n## ", rest)          # slice to the next h2 section
        section = rest[:m.start()] if m else rest
        return set(re.findall(r"^- `([a-z][a-z-]*)`", section, re.M))

    def test_severity_modifier_vocab_matches_schema(self):
        self.assertEqual(
            validate.SEVERITY_MODIFIER_VOCAB,
            self._schema_terms("## Severity-modifier vocabulary"))
        self.assertEqual(len(validate.SEVERITY_MODIFIER_VOCAB), 8)

    def test_disposition_vocab_matches_schema(self):
        self.assertEqual(
            validate.DISPOSITION_VOCAB,
            self._schema_terms("## Finding disposition vocabulary"))

    def test_disposition_default_and_nondefect_set(self):
        self.assertIn("defect", validate.DISPOSITION_VOCAB)
        self.assertEqual(
            validate.DISPOSITION_VOCAB - {"defect"},
            {"control-present", "not-applicable", "correct-substrate"})


class TestCriteriaConsolidation(unittest.TestCase):
    CLUSTER_CODES = [
        "ARC-D3A", "ARC-D3B", "QAL-C1C", "QAL-C1D", "QAL-C2B", "ARC-G1B",
        "ARC-G2A", "ARC-G2B", "ARC-F1E",                       # cluster 1
        "SEC-F1B", "ARC-F2G", "COD-B2C",                       # cluster 2
        "TST-B2A", "TST-B1C", "TST-B1A", "TST-B1E", "TST-G3F", # cluster 3
        "QAL-H1A", "ARC-A1C",                                  # cluster 4
        "AGT-A1A", "AGT-A1B",                                  # cluster 5
    ]
    RECIPROCAL_PAIRS = [
        ("ARC-D3A", "ARC-D3B"), ("QAL-C1C", "QAL-C1D"), ("QAL-C2B", "ARC-G1B"),
        ("ARC-G2A", "ARC-G2B"),
        ("SEC-F1B", "COD-B2C"), ("ARC-F2G", "COD-B2C"), ("SEC-F1B", "ARC-F2E"),
        ("COD-B2C", "COD-B1A"),
        ("TST-G3F", "TST-B2A"), ("TST-G3F", "TST-B1C"), ("TST-G3F", "TST-B1A"),
        ("TST-G3F", "TST-B1E"), ("TST-B1C", "TST-B1E"),
        ("QAL-H1A", "ARC-A1C"), ("AGT-A1A", "AGT-A1B"),
    ]

    def _entries(self):
        import validate
        docs = validate.load_domains(os.path.join(ROOT, "domains"))
        return {c: e for d in docs.values() for c, e in (d.get("entries") or {}).items()}

    def test_cluster_codes_have_criteria(self):
        e = self._entries()
        for c in self.CLUSTER_CODES:
            self.assertTrue((e[c].get("criteria") or "").strip(), f"{c} needs criteria")

    def test_reciprocal_see_also_pairs(self):
        e = self._entries()
        for a, b in self.RECIPROCAL_PAIRS:
            self.assertIn(b, e[a].get("see_also") or [], f"{a} -> {b}")
            self.assertIn(a, e[b].get("see_also") or [], f"{b} -> {a}")

    def test_no_name_or_severity_drift_vs_release(self):
        # criteria/see_also only — a cluster code's name+severity must equal the
        # frozen 0.2.0 release (all cluster codes predate the 0.2.x tiers).
        released = json.load(open(os.path.join(ROOT, "build", "ocrdb-0.2.0.json")))
        rel = {c: v for dom in released["domains"].values()
               for c, v in dom["entries"].items()}
        e = self._entries()
        for c in self.CLUSTER_CODES + ["ARC-A3A", "QAL-D1A", "COD-B1A", "ARC-F2E",
                                       "TST-C2B", "TST-G1B"]:
            self.assertEqual(e[c]["name"], rel[c]["name"], c)
            self.assertEqual(e[c]["default_severity"], rel[c]["default_severity"], c)


class TestCatalogIntegrityFixes(unittest.TestCase):
    def test_duplicate_entry_code_is_rejected(self):  # DB-001
        import validate
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "sec.yml"), "w", encoding="utf-8") as fh:
                fh.write(
                    "domain: SEC\nname: security\n"
                    "areas: {A: {name: injection, categories: {1: cmd}}}\n"
                    "entries:\n"
                    "  SEC-A1A: {name: first, default_severity: HIGH,"
                    " status: active, provenance: [corpus]}\n"
                    "  SEC-A1A: {name: second, default_severity: LOW,"
                    " status: active, provenance: [corpus]}\n")
            with self.assertRaises(SystemExit) as cm:
                validate.load_domains(tmp)
            self.assertIn("duplicate key", str(cm.exception))
            self.assertIn("SEC-A1A", str(cm.exception))

    def test_area_missing_display_name_is_error(self):  # COD001
        import validate
        docs = {"sec.yml": {
            "domain": "SEC", "name": "security",
            "areas": {"A": {"categories": {"1": "cmd"}}},  # area has no 'name'
            "entries": {"SEC-A1A": {"name": "x-name", "default_severity": "HIGH",
                                    "status": "active", "provenance": ["corpus"]}},
        }}
        errors = validate.validate_schema(docs)[0]
        self.assertTrue(any("area A missing display 'name'" in e for e in errors),
                        errors)

    def test_build_artifacts_written_atomically(self):  # DB-002
        import build_bundle
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "x.json")
            build_bundle._atomic_write(p, "hi\n")
            self.assertEqual(open(p, encoding="utf-8").read(), "hi\n")
            self.assertEqual(sorted(os.listdir(tmp)), ["x.json"])  # no temp left
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(io.StringIO()):
                build_bundle.main(["--version", "0.0.0-test",
                                   "--domains-dir", os.path.join(ROOT, "domains"),
                                   "--out", tmp])
            self.assertEqual(
                [f for f in os.listdir(tmp) if f.endswith(".tmp")], [])

    def test_escaped_pipe_in_cell_kept_literal(self):  # DB-003
        import build_migration
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "removals.md")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write("| # | Removed | Survivor | Note |\n|---|---|---|---|\n")
                fh.write("| 1 | SEC-A1A | SEC-B1B | a \\| b |\n")  # escaped pipe
            parsed = build_migration.parse_removals(src)
            self.assertIn("SEC-A1A", parsed)
            self.assertEqual(parsed["SEC-A1A"]["survivors"], ["SEC-B1B"])
            self.assertEqual(parsed["SEC-A1A"]["note"], "a | b")  # literal | kept

    def test_control_char_in_display_field_is_error(self):  # SEC-102
        import validate

        def docs(examples):
            return {"sec.yml": {
                "domain": "SEC", "name": "security",
                "areas": {"A": {"name": "injection", "categories": {"1": "cmd"}}},
                "entries": {"SEC-A1A": {
                    "name": "x-name", "default_severity": "HIGH",
                    "status": "active", "provenance": ["corpus"],
                    "examples": examples,
                }}}}

        errors = validate.validate_schema(docs(["clean", "bad\x07here"]))[0]
        self.assertTrue(any("examples[1]" in e and "control character" in e
                            for e in errors), errors)
        # a legitimate '</script>' in an example stays valid — the generators
        # escape it at the sink; only control bytes are rejected at the source.
        clean = validate.validate_schema(docs(["contains </script> literally"]))[0]
        self.assertFalse(any("examples" in e for e in clean), clean)


class TestToolingCoverageGaps(unittest.TestCase):
    def _entry_docs(self, **entry_extra):
        e = {"name": "x-name", "default_severity": "HIGH", "status": "active",
             "provenance": ["corpus"]}
        e.update(entry_extra)
        return {"sec.yml": {
            "domain": "SEC", "name": "security",
            "areas": {"A": {"name": "x", "categories": {"1": "c"}}},
            "entries": {"SEC-A1A": e}}}

    def test_build_migration_main_writes_file(self):  # TEST-001
        import build_migration
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "mig.json")
            with redirect_stdout(io.StringIO()):
                rc = build_migration.main([
                    "--source", os.path.join(ROOT, "migrations",
                                             "0.1.0-to-0.2.0.md"),
                    "--from", os.path.join(ROOT, "build", "ocrdb-0.1.0.json"),
                    "--to", os.path.join(ROOT, "build", "ocrdb-0.2.0.json"),
                    "--from-version", "0.1.0", "--to-version", "0.2.0",
                    "--out", out])
            self.assertEqual(rc, 0)
            committed = json.load(open(
                os.path.join(ROOT, "build", "ocrdb-0.2.0-migration.json")))
            self.assertEqual(json.load(open(out)), committed)

    def test_baseline_stability_wiring_fires(self):  # TEST-003
        import build_bundle, validate
        with tempfile.TemporaryDirectory() as tmp:
            baseline = os.path.join(tmp, "baseline.json")
            with open(baseline, "w", encoding="utf-8") as fh:  # code absent now
                json.dump({"domains": {"SEC": {"entries":
                          {"SEC-Z9Z": {"name": "phantom-code"}}}}}, fh)
            doms = os.path.join(ROOT, "domains")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as e1:
                rc1 = build_bundle.main(["--version", "0.0.0-test",
                                         "--domains-dir", doms,
                                         "--baseline", baseline, "--out", tmp])
            self.assertEqual(rc1, 1)
            self.assertIn("SEC-Z9Z", e1.getvalue())
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as e2:
                rc2 = validate.main(["--domains-dir", doms, "--baseline", baseline])
            self.assertEqual(rc2, 1)
            self.assertIn("SEC-Z9Z", e2.getvalue())

    def test_cross_domain_duplicate_name_warns(self):  # TEST-004
        import validate
        area = {"A": {"name": "x", "categories": {"1": "c"}}}
        common = {"default_severity": "LOW", "status": "active",
                  "provenance": ["corpus"]}
        docs = {
            "sec.yml": {"domain": "SEC", "name": "security", "areas": area,
                        "entries": {"SEC-A1A": {"name": "shared-name", **common}}},
            "cod.yml": {"domain": "COD", "name": "correctness", "areas": area,
                        "entries": {"COD-A1A": {"name": "shared-name", **common}}},
        }
        _e, warnings, _c = validate.validate_schema(docs)
        self.assertTrue(any("cross-domain duplicate name 'shared-name'" in w
                            for w in warnings), warnings)

    def test_character_cwe_recurrence_validators(self):  # TEST-006
        import validate
        self.assertTrue(any("character" in e for e in
                            validate.validate_schema(
                                self._entry_docs(character="bogus"))[0]))
        self.assertTrue(any("cwe" in e for e in
                            validate.validate_schema(
                                self._entry_docs(cwe=["notacwe"]))[0]))
        self.assertTrue(any("recurrence" in e for e in
                            validate.validate_schema(
                                self._entry_docs(recurrence=0))[0]))
        ok = validate.validate_schema(self._entry_docs(
            character="opportunity", cwe=["CWE-79"], iso5055_measure=["security"],
            recurrence=3))[0]
        self.assertFalse(any(("character" in e or "cwe" in e or "recurrence" in e)
                             for e in ok), ok)

    def test_catalog_html_data_fields_match_bundle(self):  # TEST-007
        import build_bundle, build_catalog
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(io.StringIO()):
                build_bundle.main(["--version", "0.0.0-test",
                                   "--domains-dir", os.path.join(ROOT, "domains"),
                                   "--out", tmp])
            bundle = json.load(open(os.path.join(tmp, "ocrdb-0.0.0-test.json")))
            html = build_catalog.build_html(bundle)
            blob = html.split("const DATA=", 1)[1].split(";\nconst DOMAINS=", 1)[0]
            recs = {r["code"]: r for r in json.loads(blob)}
            allc = {c: e for d in bundle["domains"].values()
                    for c, e in d["entries"].items()}
            self.assertEqual(set(recs), set(allc))  # every code rendered once
            code = next(c for c, e in sorted(allc.items()) if e.get("cwe"))
            b, r = allc[code], recs[code]
            self.assertEqual(r["sev"], b["default_severity"], code)
            self.assertEqual(r["cwe"], b["cwe"], code)
            self.assertEqual(r["domain"], code[:3], code)
            self.assertEqual(r["area"], f"{code[:3]}-{code.split('-')[1][0]}", code)


class TestReleaseIngestGuard(unittest.TestCase):
    """candidate-domain-protocol §4: validate.py and build_bundle.py must refuse
    to ingest any file outside the repository's own domains/, so a provisional or
    candidate skeleton in OCRDb YAML shape can never be built into a shipped
    bundle. Two layers: a release-root pin on both CLIs, and a symlink-escape
    check in the shared loader."""

    def _fake_catalog(self, dom_dir):
        """A schema-valid single-domain file, so a failure to refuse would
        otherwise proceed toward a real build — isolating the guard from schema
        and parity errors."""
        os.makedirs(dom_dir, exist_ok=True)
        with open(os.path.join(dom_dir, "sec.yml"), "w", encoding="utf-8") as fh:
            fh.write("domain: SEC\nname: security\n"
                     "areas: {A: {name: x, categories: {1: c}}}\n"
                     "entries:\n"
                     "  SEC-A1A: {name: provisional-thing, default_severity: LOW,"
                     " status: active, provenance: [corpus]}\n")

    def test_build_bundle_refuses_noncanonical_domains_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            dom = os.path.join(tmp, "domains")
            self._fake_catalog(dom)
            out = os.path.join(tmp, "out")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    build_bundle.main(["--version", "9.9.9",
                                       "--domains-dir", dom, "--out", out])
            self.assertIn("refusing to ingest", str(cm.exception))
            self.assertFalse(os.path.exists(out))  # never reached the build

    def test_validate_refuses_noncanonical_domains_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            dom = os.path.join(tmp, "domains")
            self._fake_catalog(dom)
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    validate.main(["--domains-dir", dom])
            self.assertIn("refusing to ingest", str(cm.exception))

    def test_canonical_domains_dir_still_builds(self):
        # regression: the real repository catalog must still build cleanly
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                rc = build_bundle.main(["--version", "9.9.9", "--domains-dir",
                                        os.path.join(ROOT, "domains"),
                                        "--out", tmp])
            self.assertEqual(rc, 0)
            self.assertTrue(os.path.exists(os.path.join(tmp, "ocrdb-9.9.9.json")))

    def test_dotted_path_resolving_to_canonical_is_accepted(self):
        # the guard compares real paths, so a path spelled with .. that RESOLVES
        # to <repo>/domains is accepted (no raise)
        validate.assert_release_domains_dir(
            os.path.join(ROOT, "tools", "..", "domains"))

    def test_load_domains_refuses_symlink_escape(self):
        # a symlink inside the ingest dir pointing OUTSIDE it (a panel file
        # smuggled in through domains/) is refused loudly, not followed
        with tempfile.TemporaryDirectory() as tmp:
            dom = os.path.join(tmp, "domains")
            os.makedirs(dom)
            outside = os.path.join(tmp, "evil.yml")
            with open(outside, "w", encoding="utf-8") as fh:
                fh.write("domain: MOC\nname: model\nareas: {}\nentries: {}\n")
            os.symlink(outside, os.path.join(dom, "moc.yml"))
            with self.assertRaises(SystemExit) as cm:
                validate.load_domains(dom)
            self.assertIn("outside", str(cm.exception).lower())


if __name__ == "__main__":
    unittest.main()


class TestSeverityRangeAndGuides(unittest.TestCase):
    """0.7.0: every entry carries a severity_range whose bounds each have a
    rung, and every level carries guide text (SCHEMA "Guides", "severity_range")."""

    def _errs(self, rng, default="MEDIUM"):
        return validate.severity_range_errors("X", default, rng)

    def test_real_catalog_has_a_range_and_guides_everywhere(self):
        docs = _real_docs()
        for doc in docs.values():
            self.assertTrue(doc.get("guide"), doc["domain"])
            for ak, a in doc["areas"].items():
                self.assertTrue(a.get("guide"), (doc["domain"], ak))
                self.assertEqual(set(map(str, a["categories"])),
                                 set(map(str, a.get("category_guides") or {})),
                                 (doc["domain"], ak))
            for code, e in doc["entries"].items():
                self.assertIn("severity_range", e, code)

    def test_locked_range_is_valid(self):
        self.assertEqual(self._errs({"floor": "MEDIUM", "ceiling": "MEDIUM"}), [])

    def test_ceiling_above_default_needs_a_rung_that_reaches_it(self):
        self.assertTrue(self._errs({"floor": "MEDIUM", "ceiling": "HIGH"}))
        self.assertEqual(self._errs({"floor": "MEDIUM", "ceiling": "HIGH", "raise_when": [
            {"to": "HIGH", "condition": "reachable from an unauthenticated request"}]}), [])

    def test_floor_below_default_needs_a_rung_that_reaches_it(self):
        self.assertTrue(self._errs({"floor": "LOW", "ceiling": "MEDIUM"}))

    def test_default_outside_the_range_is_refused(self):
        self.assertTrue(self._errs({"floor": "HIGH", "ceiling": "HIGH"}))

    def test_rung_outside_its_side_is_refused(self):
        self.assertTrue(self._errs({"floor": "MEDIUM", "ceiling": "HIGH", "raise_when": [
            {"to": "HIGH", "condition": "x"}, {"to": "CRITICAL", "condition": "y"}]}))
        self.assertTrue(self._errs({"floor": "LOW", "ceiling": "MEDIUM", "lower_when": [
            {"to": "LOW", "condition": "x"}, {"to": "MEDIUM", "condition": "y"}]}))

    def test_rung_shape_and_condition_text_are_checked(self):
        self.assertTrue(self._errs({"floor": "MEDIUM", "ceiling": "HIGH", "raise_when": [
            {"to": "HIGH", "condition": " "}]}))
        self.assertTrue(self._errs({"floor": "MEDIUM", "ceiling": "HIGH", "raise_when": [
            {"to": "HIGH"}]}))
        self.assertTrue(self._errs({"floor": "MEDIUM", "ceiling": "MEDIUM", "bogus": 1}))

    def test_category_guide_for_an_unknown_category_is_refused(self):
        docs = copy.deepcopy(_real_docs())
        doc = docs["acc.yml"] if "acc.yml" in docs else next(iter(docs.values()))
        area = next(iter(doc["areas"].values()))
        area["category_guides"]["9"] = "points nowhere"
        self.assertTrue(any("category_guides 9" in e for e in validate.validate_schema(docs)[0]))

    def test_bundle_carries_the_domain_guide(self):
        bundle = build_bundle.build_bundle(_real_docs(), "0.0.0-test")
        for dom in bundle["domains"].values():
            self.assertTrue(dom.get("guide"))


class TestGuideFile(unittest.TestCase):
    """0.7.0: build/ocrdb-<ver>-guide.tsv, the greppable routing hierarchy.
    Its format is fixed by panopticon's render_guide_tsv (byte-identical)."""

    def _build(self, out):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            rc = build_bundle.main(["--version", "0.0.0-test",
                                    "--domains-dir", os.path.join(ROOT, "domains"),
                                    "--out", out])
        self.assertEqual(rc, 0)
        with open(os.path.join(out, "ocrdb-0.0.0-test-guide.tsv"), "rb") as fh:
            return fh.read()

    def test_build_writes_one_row_per_domain_area_category_and_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = self._build(tmp)
            bundle = json.load(open(os.path.join(tmp, "ocrdb-0.0.0-test.json")))
        text = raw.decode("utf-8")
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\r", text)
        rows = [line.split("\t") for line in text.splitlines()]
        expected = {}
        for dc, dom in bundle["domains"].items():
            expected[dc] = "domain"
            for ak, area in dom["areas"].items():
                expected[f"{dc}-{ak}"] = "area"
                for ck in area["categories"]:
                    expected[f"{dc}-{ak}{ck}"] = "category"
            for code in dom["entries"]:
                expected[code] = "code"
        got = {r[0]: r[1] for r in rows}
        self.assertEqual(len(rows), len(got), "a key appears twice")
        self.assertEqual(got, expected)
        self.assertEqual(sum(1 for r in rows if r[1] == "code"), 457)
        for r in rows:
            self.assertEqual(len(r), 5 if r[1] == "code" else 4, r[0])
            for field in r:
                self.assertEqual(field, " ".join(field.split()), r[0])
        by_key = {r[0]: r for r in rows}
        sec = bundle["domains"]["SEC"]
        self.assertEqual(by_key["SEC"][2:], ["Security", " ".join(sec["guide"].split())])
        self.assertEqual(by_key["SEC-A1"][3],
                         " ".join(sec["areas"]["A"]["category_guides"]["1"].split()))
        self.assertTrue(by_key["SEC-A3A"][3].startswith("CRITICAL ("))
        self.assertTrue(by_key["SEC-A3A"][4].startswith("see_also: "))
        # hierarchical order: each code follows its own category row
        keys = [r[0] for r in rows]
        self.assertLess(keys.index("SEC-A1"), keys.index("SEC-A1A"))
        self.assertLess(keys.index("SEC-A1A"), keys.index("SEC-A2"))

    def test_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._build(os.path.join(tmp, "a")),
                             self._build(os.path.join(tmp, "b")))

    def test_embedded_tabs_and_newlines_are_collapsed(self):
        import build_guide
        bundle = build_bundle.build_bundle(_real_docs(), "0.0.0-test")
        sec = bundle["domains"]["SEC"]
        sec["guide"] = "line one\nline\ttwo\r\n  three"
        sec["areas"]["A"]["category_guides"]["1"] = "a\tb\nc"
        sec["entries"]["SEC-A1A"]["name"] = "tab\there"
        text = build_guide.render_guide_tsv(bundle)
        for line in text.splitlines():
            self.assertIn(len(line.split("\t")), (4, 5), line)
        rows = {line.split("\t")[0]: line.split("\t") for line in text.splitlines()}
        self.assertEqual(rows["SEC"][3], "line one line two three")
        self.assertEqual(rows["SEC-A1"][3], "a b c")
        self.assertEqual(rows["SEC-A1A"][2], "Tab here")

    def test_no_guides_writes_no_guide_file(self):
        import build_guide
        bundle = build_bundle.build_bundle(_real_docs(), "0.0.0-test")
        for dom in bundle["domains"].values():
            dom.pop("guide", None)
            for area in dom["areas"].values():
                area.pop("guide", None)
                area.pop("category_guides", None)
        self.assertIsNone(build_guide.render_guide_tsv(bundle))
        # no guide file, so the menus name none
        menus = build_bundle.build_menus(bundle, build_guide.render_guide_tsv(bundle))
        self.assertNotIn("guide.tsv", menus)
        self.assertNotIn("Guide: ", menus)
        self.assertEqual(menus.splitlines()[:3],
                         ["# OCRDb menus — Gate C form (generated; do not edit)",
                          "Version: 0.0.0-test", ""])

    def test_no_guides_build_writes_no_guide_file_and_no_pointer(self):
        # the 0.6.0 bundle predates guides: a rebuild from it names no guide file
        base = json.load(open(os.path.join(ROOT, "build/ocrdb-0.6.0.json")))
        import build_guide
        self.assertIsNone(build_guide.render_guide_tsv(base))
        self.assertNotIn("guide.tsv", build_bundle.build_menus(
            base, build_guide.render_guide_tsv(base)))

    def test_guides_appear_in_catalog_and_menus(self):
        import build_catalog
        import build_guide
        bundle = build_bundle.build_bundle(_real_docs(), "0.0.0-test")
        md = build_catalog.build_markdown(bundle)
        menus = build_bundle.build_menus(bundle, build_guide.render_guide_tsv(bundle))
        for dom in bundle["domains"].values():
            g = " ".join(dom["guide"].split())
            self.assertIn(g, md)
            self.assertIn("Guide: " + g, menus)
            for area in dom["areas"].values():
                ag = " ".join(area["guide"].split())
                self.assertIn(ag, md)
                # menus are prompt-facing: domain guide only (owner 2026-10-27)
                self.assertNotIn(ag, menus)
                for cg in area["category_guides"].values():
                    cg = " ".join(cg.split())
                    self.assertIn(cg, md)
                    self.assertNotIn(cg, menus)
        # each guide sits under its own heading
        sec = bundle["domains"]["SEC"]
        self.assertIn("**SEC-A1 · command-execution**\n\n"
                      + " ".join(sec["areas"]["A"]["category_guides"]["1"].split()), md)
        self.assertIn("### SEC-A1 command-execution\nSEC-A1A ", menus)
        self.assertEqual(menus.count("Guide: "), len(bundle["domains"]))
        self.assertIn("Area and category guides: grep ocrdb-0.0.0-test-guide.tsv"
                      " by key, e.g. '^COD-H'", menus.splitlines()[2])

    def test_html_carries_guides_and_keeps_script_breakout_escaped(self):
        import build_catalog
        payload = "</script><img src=x onerror=alert(1)>"
        bundle = {
            "version": "0.0.0-test", "license": "test",
            "domains": {"SEC": {
                "name": "security", "guide": "domain " + payload,
                "areas": {"A": {"name": "injection", "guide": "area " + payload,
                                "categories": {"1": "cmd"},
                                "category_guides": {"1": "cat " + payload + " __DATA__"}}},
                "entries": {"SEC-A1A": {"name": "x-entry", "default_severity": "HIGH"}},
            }},
        }
        out = build_catalog.build_html(bundle)
        self.assertNotIn("</script><img", out)
        self.assertEqual(out.count("</script>"), 1)
        domains = out.split("const DOMAINS=", 1)[1].split(";\nconst GUIDES=", 1)[0]
        guides = out.split("const GUIDES=", 1)[1].split(";\n", 1)[0]
        self.assertEqual(json.loads(domains)[0]["guide"], "domain " + payload)
        self.assertEqual(json.loads(guides), {
            "SEC-A": {"name": "injection", "guide": "area " + payload},
            "SEC-A1": {"name": "cmd", "guide": "cat " + payload + " __DATA__"}})
        data = out.split("const DATA=", 1)[1].split(";\nconst DOMAINS=", 1)[0]
        self.assertEqual(json.loads(data)[0]["category"], "SEC-A1")

    # -- review nits (seat review, APPROVE WITH NITS) --------------------------

    _SYNTH = """domain: SEC
name: security
guide: Synthetic SEC guide.
areas:
  A:
    name: injection
    guide: Synthetic area guide.
    categories:
      1: command-execution
    category_guides:
      '1': Synthetic category guide for int-keyed category one.
entries:
  SEC-A1A:
    name: synthetic-entry
    default_severity: HIGH
    status: active
    provenance: [corpus]
    definition: A synthetic entry.
    criteria: Qualifies in this synthetic test only.
"""

    def _synth_main(self, tmp, text):
        dom_dir = os.path.join(tmp, "domains")
        os.makedirs(dom_dir, exist_ok=True)
        with open(os.path.join(dom_dir, "sec.yml"), "w", encoding="utf-8") as fh:
            fh.write(text)
        out = os.path.join(tmp, "out")
        err = io.StringIO()
        from unittest import mock
        # a one-domain synthetic catalog: domain-list parity is not under test
        with redirect_stdout(io.StringIO()), redirect_stderr(err), \
                mock.patch.object(build_bundle.validate_mod, "domain_parity_errors",
                                  return_value=[]):
            rc = build_bundle.main(["--version", "0.0.0-test", "--domains-dir", dom_dir,
                                    "--out", out], enforce_release_root=False)
        self.assertEqual(rc, 0, err.getvalue())
        return os.path.join(out, "ocrdb-0.0.0-test-guide.tsv")

    def test_int_keyed_yaml_category_still_finds_its_guide(self):
        # YAML `1:` is an int key; JSON makes it "1". The guide is rendered from
        # the shipped JSON, so the category guide row carries its text.
        with tempfile.TemporaryDirectory() as tmp:
            path = self._synth_main(tmp, self._SYNTH)
            with open(path, encoding="utf-8") as fh:
                rows = {line.split("\t")[0]: line.split("\t") for line in fh.read().splitlines()}
        self.assertEqual(rows["SEC-A1"], ["SEC-A1", "category", "Command execution",
                                          "Synthetic category guide for int-keyed category one."])
        self.assertEqual(rows["SEC-A1A"][1], "code")

    def test_a_build_with_no_guides_removes_a_stale_guide_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._synth_main(tmp, self._SYNTH)
            self.assertTrue(os.path.isfile(path))
            menus = os.path.join(tmp, "out", "ocrdb-0.0.0-test-menus.md")
            self.assertIn("guide.tsv", open(menus, encoding="utf-8").read())
            no_guides = "\n".join(line for line in self._SYNTH.splitlines()
                                  if "guide" not in line.lower()
                                  and "Synthetic category" not in line) + "\n"
            self.assertEqual(self._synth_main(tmp, no_guides), path)
            self.assertFalse(os.path.lexists(path))
            self.assertNotIn("guide.tsv", open(menus, encoding="utf-8").read())

    def test_matches_the_panopticon_golden_file(self):
        # tests/fixtures/guide-bundle.panopticon-7ec7ac9c.tsv was produced by
        # panopticon's render_guide_tsv (skill/scripts/ocrdb.py) at panopticon
        # commit 7ec7ac9c from tests/fixtures/guide-bundle.json. Panopticon is the
        # reference for this format: OCRDb's renderer must reproduce it byte for
        # byte. The fixture has tabs and newlines in guides and names, a domain
        # with no guides, a deprecated code, a code with no area, and categories
        # 1/2/10 (numeric order, longest-prefix assignment).
        import build_guide
        fx = os.path.join(ROOT, "tests", "fixtures")
        with open(os.path.join(fx, "guide-bundle.json"), encoding="utf-8") as fh:
            bundle = json.load(fh)
        with open(os.path.join(fx, "guide-bundle.panopticon-7ec7ac9c.tsv"), "rb") as fh:
            golden = fh.read()
        self.assertEqual(build_guide.render_guide_tsv(bundle).encode("utf-8"), golden)
        # the fixture exercises what it claims: a deprecated code still gets a row
        self.assertEqual(bundle["domains"]["AAA"]["entries"]["AAA-A1B"]["status"], "deprecated")
        self.assertIn(b"AAA-A1B\tcode\tRetired code", golden)
        self.assertIn(b"BBB\tdomain\tBravo\t\n", golden)

    def test_html_without_guides_is_the_pre_guide_page(self):
        # A catalog with no guides renders exactly as before guides existed: no
        # GUIDES block, no guide styles, no category subheadings, and records
        # without the category field.
        import build_catalog
        with open(os.path.join(ROOT, "build", "ocrdb-0.6.0.json"), encoding="utf-8") as fh:
            base = json.load(fh)
        out = build_catalog.build_html(base)
        with open(os.path.join(ROOT, "build", "ocrdb-0.6.0.html"), encoding="utf-8",
                  newline="") as fh:
            self.assertEqual(out, fh.read())  # the committed 0.6.0 page, byte for byte
        self.assertNotIn("GUIDES", out)
        self.assertNotIn(".guide{", out)
        self.assertNotIn('"h4"', out)
        data = out.split("const DATA=", 1)[1].split(";\nconst DOMAINS=", 1)[0]
        self.assertNotIn("category", json.loads(data)[0])
        domains = out.split("const DOMAINS=", 1)[1].split(";\n", 1)[0]
        self.assertEqual(sorted(json.loads(domains)[0]), ["code", "name"])
        guided = build_catalog.build_html(build_bundle.build_bundle(_real_docs(), "0.0.0-test"))
        self.assertIn("const GUIDES=", guided)
        # a category subheading is drawn only where that category has a guide
        self.assertIn("if(cg&&cg.guide){wrap.appendChild(el(\"h4\"", guided)

    def test_a_broken_guide_patch_leaves_the_views_on_disk_untouched(self):
        import build_catalog
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            bundle = os.path.join(tmp, "b.json")
            with open(bundle, "w", encoding="utf-8") as fh:
                json.dump(build_bundle.build_bundle(_real_docs(), "0.0.0-test"), fh)
            html_path = os.path.join(tmp, "ocrdb-0.0.0-test.html")
            md_path = os.path.join(tmp, "CATALOG.md")
            for path in (html_path, md_path):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write("old view\n")
            broken = [("anchor that is not in the template", "x")]
            with mock.patch.object(build_catalog, "GUIDE_PATCHES", broken), \
                    redirect_stdout(io.StringIO()):
                with self.assertRaises(RuntimeError):
                    build_catalog.main(["--bundle", bundle, "--out", tmp,
                                        "--html-out", tmp])
            for path in (html_path, md_path):
                with open(path, encoding="utf-8") as fh:
                    self.assertEqual(fh.read(), "old view\n", path)
            self.assertEqual(sorted(os.listdir(tmp)),
                             ["CATALOG.md", "b.json", "ocrdb-0.0.0-test.html"])

    def test_build_refuses_a_version_that_is_not_semver(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "out")
            os.makedirs(out)
            victim = os.path.join(tmp, "x-guide.tsv")
            with open(victim, "w") as fh:
                fh.write("keep\n")
            for bad in ("../../x", "/x", "../x", "0.7.0/../x", "0.7", "0.7.0..1", "0.7.0-a/b"):
                err = io.StringIO()
                with redirect_stdout(io.StringIO()), redirect_stderr(err):
                    rc = build_bundle.main(["--version", bad, "--domains-dir",
                                            os.path.join(ROOT, "domains"), "--out", out])
                self.assertNotEqual(rc, 0, bad)
                self.assertIn("not X.Y.Z", err.getvalue(), bad)
            self.assertEqual(os.listdir(out), [])
            self.assertTrue(os.path.isfile(victim))
