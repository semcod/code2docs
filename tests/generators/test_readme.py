from tests.generators.conftest import _make_result, _make_config
from code2docs.generators.readme_gen import ReadmeGenerator, MARKER_START, MARKER_END

class TestReadmeGenerator:
    def test_manual_fallback_contains_sections(self) -> None:
        config = _make_config()
        result = _make_result()
        gen = ReadmeGenerator(config, result)
        context = gen._build_context('mockproject')
        content = gen._build_manual('mockproject', config.readme.sections, context)
        assert '# mockproject' in content
        assert '## API Overview' in content
        assert '## Quick Start' in content

    def test_manual_fallback_sync_markers(self) -> None:
        config = _make_config()
        config.readme.sync_markers = True
        result = _make_result()
        gen = ReadmeGenerator(config, result)
        context = gen._build_context('mockproject')
        context['sync_markers'] = True
        content = gen._build_manual('mockproject', config.readme.sections, context)
        assert MARKER_START in content
        assert MARKER_END in content

    def test_generate_produces_output(self) -> None:
        config = _make_config()
        result = _make_result()
        gen = ReadmeGenerator(config, result)
        content = gen.generate()
        assert len(content) > 100
        assert 'mockproject' in content

    def test_build_api_section_lists_classes(self) -> None:
        config = _make_config()
        result = _make_result()
        gen = ReadmeGenerator(config, result)
        context = gen._build_context('mockproject')
        section = gen._build_api_section('mockproject', context)
        assert 'Engine' in section

    def test_build_endpoints_section_empty(self) -> None:
        section = ReadmeGenerator._build_endpoints_section('x', {'endpoints': []})
        assert section == ''

    def test_generate_license_link_format_at_project_root(self, tmp_path) -> None:
        import sys

        (tmp_path / "LICENSE").write_text("Apache License\nVersion 2.0", encoding="utf-8")
        (tmp_path / "CONTRIBUTING.md").write_text("# Contributing", encoding="utf-8")
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "api.md").write_text("# API", encoding="utf-8")
        (tmp_path / "examples").mkdir()
        (tmp_path / "pyproject.toml").write_text(
            '[project]\nname = "demo"\nversion = "1.0.0"\nlicense = {text = "Apache-2.0"}\n',
            encoding="utf-8",
        )
        expected_license = "Apache-2.0" if sys.version_info >= (3, 11) else "APACHE"
        config = _make_config()
        config.readme.sections = ["overview", "contributing", "docs_nav"]
        result = _make_result()
        result.project_path = str(tmp_path)
        gen = ReadmeGenerator(config, result)
        content = gen.generate(output_path=tmp_path / "README.md")
        assert f"**License:** [{expected_license}](./LICENSE)" in content
        assert "[(LICENSE)]" not in content
        assert "[CONTRIBUTING.md](./CONTRIBUTING.md)" in content
        assert "(./docs/api.md)" in content
        assert "(./examples)" in content

    def test_generate_relative_links_for_docs_readme(self, tmp_path) -> None:
        import sys

        (tmp_path / "LICENSE").write_text("Apache License\nVersion 2.0", encoding="utf-8")
        (tmp_path / "CONTRIBUTING.md").write_text("# Contributing", encoding="utf-8")
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "api.md").write_text("# API", encoding="utf-8")
        (tmp_path / "examples").mkdir()
        (tmp_path / "pyproject.toml").write_text(
            '[project]\nname = "demo"\nversion = "1.0.0"\nlicense = {text = "Apache-2.0"}\n',
            encoding="utf-8",
        )
        expected_license = "Apache-2.0" if sys.version_info >= (3, 11) else "APACHE"
        config = _make_config()
        config.readme.sections = ["overview", "contributing", "docs_nav"]
        result = _make_result()
        result.project_path = str(tmp_path)
        gen = ReadmeGenerator(config, result)
        content = gen.generate(output_path=tmp_path / "docs" / "README.md")
        assert f"**License:** [{expected_license}](../LICENSE)" in content
        assert "[CONTRIBUTING.md](../CONTRIBUTING.md)" in content
        assert "(api.md)" in content
        assert "(../examples)" in content
        assert "(./LICENSE)" not in content
        assert "(./docs/api.md)" not in content

    def test_registry_adapter_passes_docs_output_path(self, tmp_path) -> None:
        import sys
        from code2docs.base import GenerateContext
        from code2docs.generators._registry_adapters import ReadmeGeneratorAdapter

        (tmp_path / "LICENSE").write_text("Apache License\nVersion 2.0", encoding="utf-8")
        docs_dir = tmp_path / "docs"
        docs_dir.mkdir()
        (docs_dir / "api.md").write_text("# API", encoding="utf-8")
        (tmp_path / "pyproject.toml").write_text(
            '[project]\nname = "demo"\nversion = "1.0.0"\nlicense = {text = "Apache-2.0"}\n',
            encoding="utf-8",
        )
        expected_license = "Apache-2.0" if sys.version_info >= (3, 11) else "APACHE"
        config = _make_config()
        config.readme.sections = ["overview", "docs_nav"]
        result = _make_result()
        result.project_path = str(tmp_path)
        ctx = GenerateContext(project=tmp_path, docs_dir=docs_dir, dry_run=False)
        ReadmeGeneratorAdapter(config, result).run(ctx)
        written = (docs_dir / "README.md").read_text(encoding="utf-8")
        assert f"**License:** [{expected_license}](../LICENSE)" in written
        assert "(api.md)" in written
        assert "(./docs/api.md)" not in written