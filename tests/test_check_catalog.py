"""`make catalog` (tools/check_catalog.py): a published file never changes, and the
newest release's generated files match its bundle."""
import contextlib
import io
import json
import os
import shutil
import subprocess  # nosec B404
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_catalog  # noqa: E402

NEWEST = "0.7.0"
OLDER = "0.6.0"


def _git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # nosec B603 B607


class _Repo(unittest.TestCase):
    """A small git repository holding two real releases' files and CATALOG.md."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        os.mkdir(os.path.join(self.root, "build"))
        names = [n for n in os.listdir(os.path.join(ROOT, "build"))
                 if n.startswith("ocrdb-%s" % NEWEST) or n.startswith("ocrdb-%s" % OLDER)]
        for name in names:
            shutil.copy(os.path.join(ROOT, "build", name), os.path.join(self.root, "build"))
        shutil.copy(os.path.join(ROOT, "CATALOG.md"), self.root)
        _git(self.root, "init", "-q")
        _git(self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
             "add", ".")
        _git(self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
             "commit", "-q", "-m", "base")

    def run_check(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = check_catalog.main(["--base", "HEAD"], root=self.root)
        return code, err.getvalue()

    def path(self, rel):
        return os.path.join(self.root, rel)

    def append(self, rel, text):
        with open(self.path(rel), "a", encoding="utf-8") as fh:
            fh.write(text)


class TestPublishedFilesNeverChange(_Repo):
    def test_the_real_files_pass(self):
        self.assertEqual((0, ""), self.run_check())

    def test_an_older_release_edited(self):
        self.append("build/ocrdb-%s.json" % OLDER, " ")
        code, err = self.run_check()
        self.assertEqual(1, code)
        self.assertIn("ocrdb-%s.json: published, and now changed" % OLDER, err)

    def test_a_published_file_missing(self):
        os.remove(self.path("build/ocrdb-%s-menus.md" % OLDER))
        code, err = self.run_check()
        self.assertEqual(1, code)
        self.assertIn("ocrdb-%s-menus.md: published, and now missing" % OLDER, err)

    def test_a_new_file_is_allowed(self):
        with open(self.path("build/ocrdb-9.9.9-notes.md"), "w", encoding="utf-8") as fh:
            fh.write("new\n")
        self.assertEqual(0, self.run_check()[0])


class TestGeneratedFilesMatchTheirBundle(_Repo):
    def setUp(self):
        super().setUp()
        # Measured against a base that has no build/ files, so only the generated
        # check speaks.
        _git(self.root, "checkout", "-q", "--orphan", "empty")
        _git(self.root, "rm", "-q", "-r", "--cached", ".")
        _git(self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
             "commit", "-q", "--allow-empty", "-m", "empty")

    def test_each_generated_file_is_checked(self):
        for rel in ("CATALOG.md", "build/ocrdb-%s.html" % NEWEST,
                    "build/ocrdb-%s.sarif.json" % NEWEST, "build/ocrdb-%s-menus.md" % NEWEST,
                    "build/ocrdb-%s-guide.tsv" % NEWEST):
            with self.subTest(rel=rel):
                with open(self.path(rel), encoding="utf-8", newline="") as fh:
                    kept = fh.read()
                self.append(rel, "x")
                code, err = self.run_check()
                self.assertEqual(1, code)
                self.assertIn("%s: does not match" % rel, err)
                with open(self.path(rel), "w", encoding="utf-8", newline="") as fh:
                    fh.write(kept)
        self.assertEqual(0, self.run_check()[0])

    def test_the_newest_release_is_chosen_by_version_not_by_name(self):
        # 0.10.0 sorts before 0.7.0 as text; it must be the newest.
        with open(self.path("build/ocrdb-%s.json" % NEWEST), encoding="utf-8") as fh:
            bundle = json.load(fh)
        bundle["version"] = "0.10.0"
        with open(self.path("build/ocrdb-0.10.0.json"), "w", encoding="utf-8") as fh:
            json.dump(bundle, fh)
        self.assertEqual("ocrdb-0.10.0.json", check_catalog.newest_bundle(self.root))

    def test_a_missing_generated_file(self):
        os.remove(self.path("CATALOG.md"))
        code, err = self.run_check()
        self.assertEqual(1, code)
        self.assertIn("CATALOG.md: missing", err)


class TestTheBaseIsTheCommitThisOneWasMadeOn(unittest.TestCase):
    """`--base auto` (`check_catalog.auto_base`): in CI the first parent of the commit
    under test; on a person's machine, where the branch left main."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        _git(self.root, "init", "-q", "-b", "main")
        self.first = self.commit("first")

    def commit(self, message):
        _git(self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
             "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", message)
        return self.head()

    def head(self, ref="HEAD"):
        out = subprocess.run(["git", "rev-parse", ref], cwd=self.root, check=True,  # nosec B603 B607
                             capture_output=True, text=True)
        return out.stdout.strip()

    def test_a_pull_request_merge_reads_main_as_it_was(self):
        # GitHub's merge commit: first parent main, second the branch.
        _git(self.root, "checkout", "-q", "-b", "topic")
        branch = self.commit("branch work")
        _git(self.root, "checkout", "-q", "main")
        main = self.commit("main moved")
        _git(self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
             "-c", "commit.gpgsign=false", "merge", "-q", "--no-ff", "-m", "merge", branch)
        self.assertEqual(main, check_catalog.auto_base(self.root, "pull_request"))

    def test_a_push_to_main_reads_the_commit_before(self):
        second = self.commit("second")
        self.commit("third")
        self.assertEqual(second, check_catalog.auto_base(self.root, "push"))

    def test_a_branch_behind_main_reads_where_it_left_main(self):
        # A release merged to main after the branch was cut is not "missing" here.
        _git(self.root, "checkout", "-q", "-b", "topic")
        self.commit("branch work")
        _git(self.root, "checkout", "-q", "main")
        self.commit("a release")
        _git(self.root, "checkout", "-q", "topic")
        self.assertEqual(self.first, check_catalog.auto_base(self.root, None, "main"))

    def test_on_main_itself_reads_the_commit_before(self):
        second = self.commit("second")
        self.assertEqual(self.first, check_catalog.auto_base(self.root, None, "main"))
        self.assertNotEqual(second, check_catalog.auto_base(self.root, None, "main"))

    def test_a_full_clone_is_never_made_shallow(self):
        self.commit("second")
        check_catalog.auto_base(self.root, "push")
        out = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=self.root,  # nosec B603 B607
                             check=True, capture_output=True, text=True)
        self.assertEqual("false", out.stdout.strip())


class TestWhatCannotBeChecked(_Repo):
    def test_an_unknown_base(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(2, check_catalog.main(["--base", "no-such-ref"], root=self.root))

    def test_no_bundle(self):
        for name in os.listdir(self.path("build")):
            if name.endswith(".json") and not name.endswith(".sarif.json"):
                os.remove(self.path("build/" + name))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(2, check_catalog.main(["--base", "HEAD"], root=self.root))


if __name__ == "__main__":
    unittest.main()
