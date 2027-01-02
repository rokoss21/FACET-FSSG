# FSSG | FACET Static Site Generator

Build static HTML from local FACET v1.1 site files with the Python
[FSSG package](fssg/). The [legacy parser](https://github.com/rokoss21/FACET/tree/100079e510b919fa619540b52f8eb4a0e6ac36d7/facet-lang)
produces the site document consumed by [the generator](fssg/fssg/core.py).
It is not a Canonical JSON request for an AI model.

For AI request contracts, use [facet-fct](https://github.com/rokoss21/facet-compiler)
and the [FACET language standard](https://github.com/rokoss21/facet-standard).

<div align="center">
  <img src="https://raw.githubusercontent.com/rokoss21/FACET-FSSG/main/assets/banner.png" alt="FSSG Banner" width="100%" height="auto" style="max-width: 800px;">
  <br>
  <h3>🚀 FACET Static Site Generator</h3>
  <p><em>Render local FACET content as static pages.</em></p>
  <br>
  <blockquote>
    <p><strong>Build once, trust forever.</strong></p>
  </blockquote>
</div>

---

<div align="center">

<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/CLI_Ready-4CAF50?style=for-the-badge" alt="CLI Ready">
</p>

<p>
  <img src="https://img.shields.io/badge/Deterministic-4CAF50?style=for-the-badge" alt="Deterministic">
  <img src="https://img.shields.io/badge/FACET_Powered-FF6B6B?style=for-the-badge" alt="FACET Powered">
  </p>

</div>

## Quick start

This checkout is **FSSG 1.1.1a1**, a review build. Use the source below,
not a published package, to reproduce the compatibility checks. From the
repository root, use a fresh shell with CPython 3.14 and Git. The example
uses the pinned legacy parser and only the CLI dependency.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes --no-deps --only-binary=:all: -r tests/requirements.txt
git clone --no-checkout https://github.com/rokoss21/FACET.git .venv/legacy
git -C .venv/legacy switch --detach 100079e510b919fa619540b52f8eb4a0e6ac36d7
export PYTHONPATH="$PWD/fssg:$PWD/.venv/legacy/facet-lang"
python -BP -m fssg.cli --version
python -BP -m unittest discover -s tests -v
```

Create a site in a new directory. Paths in the configuration are relative
to the working directory, so run the last two commands inside the site:

```bash
python -BP -m fssg.cli init notes
cd notes
python -BP -m fssg.cli lint
python -BP -m fssg.cli build
```

Open `dist/index.html` and `dist/about/index.html`. Edit the matching files
in `content/` and repeat lint and build. `-c` selects a configuration file,
not a page. An installed CLI uses the equivalent `fssg lint` and `fssg build`.

## Site format and compatibility

The CLI parses `.facet` sources with **facet-lang 0.0.2** into legacy site
documents. For example, [this page](tests/site/content/guide.facet) uses
`@meta.slug` to select `dist/docs/start/index.html`. Unmarked documents
remain supported. To explicitly select the site format:

```facet
@meta
  schema_version: "1.1"
  title: "Field Notes"
@body
  h1: "Start here"
  p: "Edit this page and rebuild."
```

Unsupported versions stop lint and build with exit status 1 instead of
silently skipping the page. See the [site input rules](FSSG.md#site-input-compatibility)
for the Python renderer and the limits of this check.

[CI](.github/workflows/site-compatibility.yml) runs the same positive cases
on [the original builder](https://github.com/rokoss21/FACET-FSSG/tree/a889bc72193ca9b78fbba724f75bd4015997d7c4)
and this checkout. The [tests](tests/test_site.py) compare the [fixture](tests/site)
against [recorded inputs, parser output and output hashes](tests/golden.json).
Two clean builds must have exactly the same files and bytes: two HTML
pages and one copied asset. File timestamps, other sites, future parser
versions and additional render targets are not covered.


## 📁 Repository Layout

<div align="center">

| Directory/File | Description |
|----------------|-------------|
| **`fssg/`** | Main Python package with source code |
|  `fssg/__init__.py` | Package initialization and exports |
|  `fssg/cli.py` | Command-line interface implementation |
|  `fssg/core.py` | Core FSSG engine and processing logic |
|  `fssg/config.py` | Configuration management and validation |
|  `fssg/renderer.py` | HTML rendering and template engine |
|  `fssg/errors.py` | Error definitions and error codes |
| **`assets/`** | Visual assets (logo, banner) |
| **[`tests/site/`](tests/site/)** | Pinned site fixture |
| **[`FSSG.md`](FSSG.md)** | Compatibility rules and architecture notes |
| **[`fssg/pyproject.toml`](fssg/pyproject.toml)** | Python package configuration |
| **`README.md`** | Project documentation (this file) |
| **`LICENSE`** | MIT license file |
| **`CONTRIBUTING.md`** | Contribution guidelines |
| **`PUBLISHING.md`** | Package publishing instructions |

</div>

## Related projects

The [legacy parser](https://github.com/rokoss21/FACET) and this HTML
renderer are the two parts of the site pipeline. [FACET Agents](https://github.com/rokoss21/FACET-AGENTS),
[the MCP integration](https://github.com/rokoss21/FACET_mcp) and
[RMCP](https://github.com/rokoss21/rmcp-protocol) are separate projects.
They are not required to build the fixture or authorize its content.


## 🤝 Contributing

We welcome contributions to make FSSG even better! Here's how you can help:

### Ways to Contribute
- **🐛 Report Bugs**: Open an issue with detailed reproduction steps
- **✨ Request Features**: Share your ideas for new functionality
- **📝 Improve Documentation**: Help make docs clearer and more comprehensive
- **🧪 Write Tests**: Add test cases for edge cases and new features
- **💻 Submit Pull Requests**: Code contributions are always welcome

### Guidelines
- Follow the [FACET specification](https://github.com/rokoss21/FACET) and existing code patterns
- Provide deterministic tests alongside new features or bug fixes
- Document new error codes or functionality in `FSSG.md` and relevant specs
- Keep changes focused and well-documented

---

## 📞 Support & Community

<div align="center">

| Channel | Link | Purpose |
|---------|------|---------|
| **📚 Documentation** | [README](./README.md) | Getting started guide |
| **🐛 Issues** | [GitHub Issues](https://github.com/rokoss21/FACET-FSSG/issues) | Bug reports and feature requests |
| **💬 Discussions** | [GitHub Discussions](https://github.com/rokoss21/FACET-FSSG/discussions) | Community discussions |
| **📧 Email** | `ecsiar@gmail.com` | Direct contact |

</div>

---

## 🙏 Acknowledgments

- Built with ❤️ using Python and the FACET ecosystem
- Inspired by the need for deterministic AI tooling
- Powered by the amazing open-source community

---

<div align="center">

**⭐ If you find FSSG useful, please consider giving it a star on [GitHub](https://github.com/rokoss21/FACET-FSSG)!**

<br>

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg)](https://www.python.org/)
[![FACET Powered](https://img.shields.io/badge/Powered%20by-FACET-FF6B6B.svg)](https://github.com/rokoss21/FACET)

</div>

Enjoy building deterministic content workflows! 🚀
