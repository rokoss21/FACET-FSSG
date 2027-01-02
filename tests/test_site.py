"""Compatibility vectors for legacy site documents, not FACET AI requests."""

import hashlib
import json
import os
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from click.testing import CliRunner
from fssg.cli import main
from fssg.errors import ValidationError

from fssg import FSSSGConfig, FSSSGCore, HTMLRenderer, __version__

ROOT = Path(__file__).resolve().parent
GOLDEN = json.loads((ROOT / "golden.json").read_bytes())


def files(root):
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


def hashes(tree):
    return {path: hashlib.sha256(data).hexdigest() for path, data in tree.items()}


class SiteCompatibility(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.runner = CliRunner()

    def site(self, name):
        site = self.root / name
        shutil.copytree(ROOT / "site", site)
        config = site / "fssg.config.json"
        config.write_text(
            json.dumps(
                {
                    "paths": {
                        key: str(site / folder)
                        for key, folder in (
                            ("content", "content"),
                            ("public", "public"),
                            ("output", "dist"),
                        )
                    }
                }
            ),
            encoding="utf-8",
        )
        return config

    def test_pinned_input_documents_and_site_bytes(self):
        self.assertEqual(hashes(files(ROOT / "site")), GOLDEN["inputs"])
        builds = []
        for name in ("first", "second"):
            config = self.site(name)
            core = FSSSGCore(FSSSGConfig.from_file(config))
            docs = {p.name: core.parse_facet_file(p) for p in core.discover_content()}
            self.assertEqual(docs, GOLDEN["documents"])
            for command in ("lint", "build"):
                result = self.runner.invoke(main, [command, "-c", str(config)])
                self.assertEqual(result.exit_code, 0, result.output)
            tree = files(config.parent / "dist")
            self.assertEqual(hashes(tree), GOLDEN["outputs"])
            builds.append(tree)
        self.assertEqual(*builds)

    def test_direct_render_replays_archived_documents(self):
        docs = GOLDEN["documents"]
        renderer = HTMLRenderer(FSSSGConfig())
        for page, target in [
            ("index.facet", "index.html"),
            ("guide.facet", "docs/start/index.html"),
        ]:
            raw = renderer.render_page(docs[page], docs["site.facet"]).encode("utf-8")
            self.assertEqual(hashlib.sha256(raw).hexdigest(), GOLDEN["outputs"][target])

    def test_invalid_versions_fail_for_site_and_page_before_emission(self):
        for file in ("site.facet", "guide.facet"):
            with self.subTest(file=file):
                config = self.site(file)
                source = config.parent / "content" / file
                source.write_text(
                    source.read_text(encoding="utf-8").replace('"1.1"', '"2.0"'),
                    encoding="utf-8",
                )
                for command in ("lint", "build"):
                    result = self.runner.invoke(main, [command, "-c", str(config)])
                    self.assertEqual(result.exit_code, 1, result.output)
                    self.assertIn("Unsupported FSSG schema version", result.output)
                    self.assertIn("2.0", result.output)
                    self.assertIn(file, result.output)
                self.assertFalse((config.parent / "dist").exists())

    def test_ai_source_is_not_a_legacy_site(self):
        config = self.site("ai")
        page = config.parent / "content" / "index.facet"
        page.write_text(
            '@meta\n  facet_version: "2.2.0-alpha.12"\n@user\n  content: "Hello"\n',
            encoding="utf-8",
        )
        result = self.runner.invoke(main, ["build", "-c", str(config)])
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertIn("2.2.0-alpha.12", result.output)
        self.assertFalse((config.parent / "dist").exists())

    def test_invalid_page_cannot_report_success_or_overwrite_output(self):
        config = self.site("invalid")
        output = config.parent / "dist"
        output.mkdir()
        (output / "index.html").write_bytes(b"previous")
        page = config.parent / "content" / "guide.facet"
        page.write_text('@meta\n   title: "Bad indentation"\n', encoding="utf-8")
        result = self.runner.invoke(main, ["build", "-c", str(config)])
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertIn("guide.facet", result.output)
        self.assertEqual(files(output), {"index.html": b"previous"})

    def test_nested_site_cannot_skip_version_checks(self):
        config = self.site("nested")
        folder = config.parent / "content" / "chapter"
        folder.mkdir()
        (folder / "site.facet").write_text(
            '@meta\n  schema_version: "2.0"\n', encoding="utf-8"
        )
        result = self.runner.invoke(main, ["build", "-c", str(config)])
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertIn("Unsupported FSSG schema version", result.output)
        self.assertFalse((config.parent / "dist").exists())

    def test_renderer_rejects_wrong_formats_in_both_positions(self):
        renderer = HTMLRenderer(FSSSGConfig())
        for invalid in (
            {"schema_version": "2.0"},
            {"metadata": {"schema_version": "2.0"}},
            {"metadata": {"facet_version": "2.2.0-alpha.12"}},
            {"messages": [], "tools": []},
            {"meta": []},
            {"meta": {"schema_version": None}},
            {"meta": {"schema_version": 1.1}},
            {"schema_version": "1.1", "meta": {"schema_version": "2.0"}},
            {"meta": {"facet_version": "2.2.0-alpha.12"}},
            {"metadata": {"facet_version": "2.1.3"}, "messages": [], "tools": []},
        ):
            with self.subTest(document=invalid):
                for args in ((invalid, {}), ({}, invalid)):
                    with self.assertRaises(ValidationError):
                        renderer.render_page(*args)

    def test_unrelated_page_versions_remain_content(self):
        renderer = HTMLRenderer(FSSSGConfig())
        original = GOLDEN["documents"]["index.facet"]
        annotated = {
            **original,
            "schema_version": "1.1",
            "meta": {**original["meta"], "version": "2027", "facet_version": "1.1"},
        }
        self.assertEqual(
            renderer.render_page(annotated, {}), renderer.render_page(original, {})
        )

    def test_init_lint_build_real_pages(self):
        with self.runner.isolated_filesystem(temp_dir=str(self.root)):
            for args in (["init", "sample"], ["version"], ["--version"]):
                result = self.runner.invoke(main, args)
                self.assertEqual(result.exit_code, 0, result.output)
                if "init" not in args:
                    self.assertIn(__version__, result.output)
            os.chdir("sample")
            for command in ("lint", "build"):
                result = self.runner.invoke(main, [command])
                self.assertEqual(result.exit_code, 0, result.output)
            project = Path.cwd()
            self.assertIn(
                b"Welcome to FSSG", (project / "dist/index.html").read_bytes()
            )
            self.assertIn(
                b"About This Site", (project / "dist/about/index.html").read_bytes()
            )
