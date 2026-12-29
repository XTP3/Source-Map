"""Exercise installed-layout behavior in isolated, disposable projects."""

import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "skills" / "source-map" / "scripts"))
import source_maps as sm  # noqa: E402


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "Two Words"
        self.root.mkdir()
        self.agents = self.root / "AGENTS.md"
        self.maps = self.root / "Source Maps"
        self.index = self.maps / "INDEX.md"
        # A developer's checkout and Git identity must not affect fixtures.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_CEILING_DIRECTORIES=str(self.root.parent))
        git_env = patch.dict(os.environ, env, clear=True)
        git_env.start()
        self.addCleanup(git_env.stop)

    def run_tool(self, *args, code=0, root=None):
        log = io.StringIO()
        with redirect_stdout(log), redirect_stderr(log):
            result = sm.main(["--root", str(root or self.root), *args])
        self.assertEqual(code, result, log.getvalue())
        return log.getvalue()

    def write_map(self, name, body):
        path = self.maps / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body.encode("utf-8"))
        return path

    def init(self):
        self.run_tool("init", "--write")

    def test_preview_first_install_and_repeat(self):
        preview = self.run_tool("init")
        self.assertIn("AGENTS.md", preview)
        self.assertFalse(self.agents.exists())
        self.assertFalse(self.maps.exists())
        self.init()
        self.assertIn("Source%20Maps/INDEX.md", sm.read(self.agents))
        self.assertIn("No generated changes", self.run_tool("init", "--write"))
        self.assertIn("No generated changes", self.run_tool("sync", "--write"))
        self.run_tool("check")

    def test_preserves_existing_guidance_and_crlf(self):
        original = b"# Demo\r\n\r\nDo not publish.\r\n"
        self.agents.write_bytes(original)
        self.init()
        updated = self.agents.read_bytes()
        self.assertTrue(updated.startswith(original))
        self.assertNotIn(b"\n", updated.replace(b"\r\n", b""))
        self.init()
        self.assertEqual(self.agents.read_bytes(), updated)

    def test_legacy_map_and_handwritten_index(self):
        self.agents.write_bytes(b"# Demo\nUse `Source Maps/INDEX.md` first.\n")
        self.write_map("AUTH.md", "# Auth\n- `app.js` — Login page.\n")
        self.write_map("INDEX.md", "# Handwritten\n| Map | Scope |\n| --- | --- |\n"
                      "| `AUTH.md` | Login |\n\nOwner notes.\n")
        (self.root / "app.js").touch()
        expected = (self.index.read_bytes(), self.agents.read_bytes())
        self.init()
        self.assertIn("left intact", self.run_tool("sync", "--write"))
        self.run_tool("check")
        self.assertEqual(expected, (self.index.read_bytes(), self.agents.read_bytes()))

    def test_report_duplicate_orphan_stale_and_empty_scope(self):
        self.init()
        self.write_map("A.md", "# A\n")
        self.write_map("B.md", "# B\n")
        self.write_map("INDEX.md", "| `A.md` | Use A |\n| `A.md` | |\n"
                      "| `GONE.md` | Stale |\n| `INDEX.md` | Wrong |\n")
        log = self.run_tool("check", code=1)
        for expected in ("duplicate entry", "unindexed document B.md", "missing document GONE.md",
                         "missing reading condition", "self-reference"):
            self.assertIn(expected, log)

    def test_sync_preserves_prose_and_nested_routes(self):
        self.init()
        manual = "Links outside the table stay here.\n"
        self.index.write_bytes(self.index.read_bytes() + manual.encode())
        self.write_map("Features/INDEX.md", "# Features\nRead when tracing behavior.\n\n"
                       + sm.BEGIN + "\n" + sm.END + "\n")
        self.write_map("Features/SEARCH.md", "# Search\nRead when changing queries.\n"
                       "- `src/search.ts` — Entry\n[Rules](../Instructions/QUERY.md)\n")
        self.write_map("Instructions/QUERY.md", "# Queries\nRead when changing filters.\n")
        (self.root / "src").mkdir()
        (self.root / "src" / "search.ts").touch()
        before = self.index.read_bytes()
        self.assertIn("SEARCH.md", self.run_tool("sync"))
        self.assertEqual(before, self.index.read_bytes())
        self.run_tool("sync", "--write")
        self.assertIn("Features/INDEX.md", sm.read(self.index))
        self.assertNotIn("SEARCH.md", sm.read(self.index))
        self.assertIn("SEARCH.md", sm.read(self.maps / "Features" / "INDEX.md"))
        self.assertTrue(sm.read(self.index).endswith(manual))
        self.run_tool("check")
        self.assertIn("No generated changes", self.run_tool("sync", "--write"))

    def test_scope_change_removed_document_and_encoded_link(self):
        self.init()
        doc = self.write_map("Reference/Two words.md", "# Help\nRead when onboarding.\n")
        self.run_tool("sync", "--write")
        self.assertIn("Two%20words.md", sm.read(self.index))
        self.run_tool("check")
        doc.write_bytes(b"# Help\nRead when troubleshooting.\n")
        self.assertIn("stale", self.run_tool("check", code=1))
        self.run_tool("sync", "--write")
        self.assertIn("Troubleshooting.", sm.read(self.index))
        doc.unlink()
        self.assertIn("missing document", self.run_tool("check", code=1))
        self.run_tool("sync", "--write")
        self.run_tool("check")

    def test_incomplete_document_cannot_destroy_table(self):
        self.init()
        old = self.index.read_bytes()
        self.write_map("Features/API.md", "# Missing trigger\n")
        self.assertIn("Read when", self.run_tool("sync", "--write", code=2))
        self.assertEqual(old, self.index.read_bytes())

    def test_damaged_markers_and_user_prose_are_preserved(self):
        self.init()
        for text in [sm.BEGIN, sm.END + "\n" + sm.BEGIN,
                     sm.BEGIN + "\nimportant notes\n" + sm.END,
                     "```md\n" + sm.BEGIN + "\n" + sm.END + "\n```"]:
            self.write_map("INDEX.md", text)
            self.run_tool("sync", "--write", code=2)
            self.assertEqual(text, sm.read(self.index))

    def test_paths_links_and_fenced_examples(self):
        self.init()
        self.write_map("Features/A.md", "# A\nRead when importing.\n"
                       "- `src/missing.js` — Missing\n[Bad](../B.md)\n"
                       "[External](https://example.org/a)\n[Here](#heading)\n"
                       "```md\n- `ignore.js` — Sample\n[Example](ignore.md)\n```\n")
        self.run_tool("sync", "--write")
        log = self.run_tool("check", code=1)
        self.assertIn("src/missing.js", log)
        self.assertIn("../B.md", log)
        self.assertNotIn("ignore.", log)
        self.assertIn("2 issue(s)", log)

    def test_rejects_outside_paths(self):
        self.init()
        (self.root.parent / "outside.txt").touch()
        self.write_map("Features/OUT.md", "Read when checking boundaries.\n"
                       "- `../outside.txt` — Outside\n"
                       "- `C:\\external\\file` — Outside\n[Outside](../../../outside.txt)\n")
        self.run_tool("sync", "--write")
        self.assertIn("3 issue(s)", self.run_tool("check", code=1))

    def test_stats_and_empty_project(self):
        self.run_tool("check", code=1)
        self.assertIn("Missing", self.run_tool("sync", code=2))
        self.init()
        log = self.run_tool("stats")
        self.assertIn("~Tokens", log)
        self.assertIn("AGENTS.md", log)
        self.assertIn("INDEX.md", log)

    def test_extra_root_map_link_must_resolve(self):
        self.init()
        self.agents.write_bytes(self.agents.read_bytes() + b"[API](Source%20Maps/API.md)\n")
        self.assertIn("broken map link", self.run_tool("check", code=1))

    def test_existing_checkout_needs_verified_root(self):
        (self.root / ".git").mkdir()
        with patch.object(sm, "git", side_effect=FileNotFoundError):
            self.assertIn("Cannot confirm Git root", self.run_tool("init", "--write", code=2))
        self.assertFalse(self.agents.exists())

    def test_stale_write_is_rejected(self):
        self.init()
        old = sm.read(self.index)
        self.index.write_bytes(b"# Maintainer changes\n")
        with self.assertRaisesRegex(ValueError, "changed during"):
            sm.apply(self.root, {self.index: "replacement"}, True, {self.index: old})
        self.assertIn("Maintainer changes", sm.read(self.index))

    def test_code_example_is_not_a_root_route(self):
        self.agents.write_bytes(b"# Demo\n```\nSource Maps/INDEX.md\n```\n")
        self.init()
        self.assertIn("Source%20Maps/INDEX.md", sm.read(self.agents))
        self.run_tool("check")
        self.agents.write_bytes(b"[Source Maps/INDEX.md](wrong/INDEX.md)\n")
        self.assertIn("missing route", self.run_tool("check", code=1))

    def test_missing_index_from_real_documents(self):
        self.write_map("AUTH.md", "# Auth\nRead when changing authentication.\n")
        self.init()
        self.assertIn("AUTH.md", sm.read(self.index))
        self.run_tool("check")

    def test_nested_index_on_wrong_level(self):
        self.init()
        self.write_map("INDEX.md", "| `Features/A.md` | A |\n")
        self.write_map("Features/INDEX.md", "# Features\n")
        self.write_map("Features/A.md", "# A\n")
        log = self.run_tool("check", code=1)
        self.assertIn("wrong index", log)
        self.assertIn("unindexed document Features/INDEX.md", log)

    def test_wrong_case_does_not_pass_for_portable_paths(self):
        self.init()
        (self.root / "Server.js").touch()
        self.write_map("Features/API.md", "Read when changing routes.\n- `server.js`: Routes\n")
        self.run_tool("sync", "--write")
        self.assertIn("server.js", self.run_tool("check", code=1))

    def test_simulated_redirect_on_windows_or_unix(self):
        self.init()
        actual = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p == self.maps or actual(p)):
            self.assertIn("symlink", self.run_tool("sync", "--write", code=2))
        with patch.object(Path, "is_symlink", lambda p: p == self.agents or actual(p)):
            self.assertIn("symlink", self.run_tool("init", "--write", code=2))

    def test_redirected_target_rejected(self):
        external = self.root.parent / "real.md"
        external.write_bytes(b"Keep this")
        try:
            self.agents.symlink_to(external)
        except OSError:
            self.skipTest("User lacks permission to create symbolic links")
        self.run_tool("init", "--write", code=2)
        self.assertEqual(b"Keep this", external.read_bytes())

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, check=True)

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_git_root_and_changes(self):
        self.git("init", "-q")
        sub = self.root / "service"
        sub.mkdir()
        self.run_tool("init", "--write", root=sub)
        self.assertFalse((sub / "AGENTS.md").exists())
        self.assertTrue(self.agents.is_file())
        (sub / "old.txt").write_bytes(b"example")
        self.write_map("Features/FLOW.md", "Read when editing the flow.\n"
                       "- `service/old.txt` — Entry point.\n")
        self.run_tool("sync", "--write")
        self.git("add", ".")
        self.assertIn("service/old.txt -> Features/FLOW.md", self.run_tool("changes"))
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "Fixture")
        self.assertIn("No changed paths", self.run_tool("changes"))
        self.git("mv", "service/old.txt", "service/new file.txt")
        (sub / "new.py").touch()
        log = self.run_tool("changes", "--base", "HEAD")
        self.assertIn("service/old.txt -> Features/FLOW.md", log)
        self.assertIn("service/new file.txt -> review relevance", log)
        self.assertIn("service/new.py -> review relevance", log)
        self.run_tool("changes", "--base", "unknown-ref", code=2)


if __name__ == "__main__":
    unittest.main()
