# FSSG Python package

FSSG builds static HTML from **legacy FACET v1.1 site documents**.
This checkout is a review build, not a release announcement. It is not
a renderer for the AI request format produced by `facet-fct`.

## Build a local site

With the package and its dependencies installed in a virtual environment:

```bash
fssg init notes
cd notes
fssg lint
fssg build
```

Edit `content/index.facet` and `content/about.facet`; the build writes
`dist/index.html` and `dist/about/index.html`. Static files under `public/`
are copied to the output tree. Run commands from the site root.

## Compatibility

The optional site marker is `schema_version: "1.1"` inside `@meta`.
Unversioned legacy pages still work. An unsupported version or malformed
page now fails the build instead of being silently omitted. A failed
build is not a signal to publish previous output.

The [repository quick start](../README.md#quick-start) provides a pinned
source-only test environment. See the [site input rules](../FSSG.md#site-input-compatibility),
[compatibility tests](../tests/test_site.py) and [fixture manifest](../tests/golden.json)
for the exact coverage. This check is not a full implementation of the
historical Web DSL design or a sandbox for untrusted content.
