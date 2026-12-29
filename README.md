<!--
SPDX-FileCopyrightText: 2026 Donovan Worrell

SPDX-License-Identifier: Apache-2.0
Catalyst-File-ID: urn:uuid:9924e502-9539-46a1-82c1-6634a64edac8
-->

# Engineering Documents Toolkit (EDT)

**A Semantic Document Engineering Platform**

EDT imports, understands, validates, transforms, translates, and publishes complex technical documents while preserving provenance.

EDT is not just a format converter. It treats documents as semantic knowledge structures rather than flat text or page images. Source material is normalized into the Engineering Document Object Model (EDOM), validated for structural and semantic integrity, enriched with references and metadata, and published into reproducible output formats.

## Why EDT Exists

Technical knowledge often outlives the software, file formats, and page layouts used to create it. EDT exists to preserve that knowledge independently of presentation.

The project charter defines the mission, scope, principles, and relationship to the broader Catalyst ecosystem: [PROJECT_CHARTER.md](PROJECT_CHARTER.md).

## Current Release Target

**Package version:** 0.1.0. No release has been published yet.  
**Target:** EDT 1.0.0  
**Current phase:** Documentation Synchronization

### Supported output profile

One path is supported end to end: **canonical EDOM in; Markdown, HTML and the
validation, reference and quality reports out**. It needs Python 3.11 or later and no
other program. [examples/canonical-document](examples/canonical-document/README.md)
has the input, the retained results with their digests, the commands to run it again,
and its known limits. A test rebuilds it on every pull request.

Everything else below exists in the code and has unit tests, but no retained
end-to-end result. Treat it as experimental.

## Implemented Capabilities

### Import and Recognition

- PDF-oriented import pipeline
- OCR abstraction and Tesseract integration
- Page extraction and OCR caching
- Layout analysis for headings, paragraphs, tables, figures, equations, notes, and columns
- Semantic recognition for technical and mathematical document structures

### Canonical Document Model

- Engineering Document Object Model (EDOM)
- Tree traversal, lookup, validation, serialization, metadata, and fingerprints
- Semantic-to-EDOM metadata preservation
- Equation numbers, proof markers, captions, references, and accessibility metadata

### Validation and Quality

- Structural validation
- Semantic validation
- Caption validation
- Reference validation
- Orphaned reference detection
- Reference graph generation
- Quality report generation

### Publishing and Translation

- HTML export
- Markdown export
- EPUB export
- Translation memory support
- TMX import/export
- Unicode stress handling for translation workflows

### Build and Accessibility

- Incremental build support
- Dependency graph tracking
- Dirty-node detection
- Plugin dependency tracking
- Accessibility metadata
- ARIA annotations
- MathML support
- Figure alt text and table accessibility support

## Processing Model

```text
Source documents
    -> import
    -> OCR / extraction
    -> layout analysis
    -> semantic recognition
    -> EDOM
    -> validation
    -> reference graph
    -> quality reports
    -> publishing outputs
```

## Catalyst Ecosystem Role

Within the Catalyst ecosystem:

- **AES** defines engineering doctrine.
- **AEMS** evaluates engineering compliance.
- **EDT** provides semantic document engineering.
- **HERKULES** serves as the flagship demonstration and regression corpus.

EDT is the reusable document engine. Book-specific repositories should hold source material, editorial structure, translation assets, generated outputs, and project-specific reports.

## Project Status

| Area | Status |
| --- | --- |
| EDOM, validation, reference graph, quality reports | Supported, by the profile above |
| Markdown and HTML export from EDOM | Supported, by the profile above |
| Markdown chapters to HTML | Built in CI from [examples/minimal-book](examples/minimal-book); no EDOM reports |
| DOCX and EPUB export | Experimental. Needs Pandoc, and the build fails if it is missing |
| PDF import and OCR | Experimental. Needs `pdftoppm`, and `tesseract` for OCR |
| Layout analysis and semantic recognition | Experimental. Unit tests only |
| Translation memory and TMX | Experimental. Library functions; the CLI only adds terms |
| Incremental builds | Experimental. Library functions; `edt build` always rebuilds everything |
| PDF export | Not implemented |
| Profile-driven semantics, advanced mathematics | Planned for after 1.0 |

The [roadmap](docs/roadmap.md) lists what comes next.

## Getting Started

Run the test suite with:

```bash
make test
```

Install the package in editable mode with:

```bash
python -m pip install -e .
```

Then use the EDT CLI from the repository root or an EDT project workspace.
For PDF project imports, the `primary_pdf`, `edom`, `reports` and `pages`
paths in `edt/project.yml` are relative to the project or absolute within
it; paths outside the project are refused. A source PDF file symlink may
refer to an external source, but its provenance directory and the three
manifest-selected output directories must resolve inside the project.
Relative project roots are normalized before locating the manifest.

## Development Expectations

- Keep changes small and reviewable.
- Add tests for every new capability.
- Preserve semantic meaning before formatting.
- Keep Unicode, accessibility, provenance, and validation requirements in scope.
- Keep documentation synchronized with implementation.

## Documentation Roadmap

The next documentation work will add:

- Architecture handbook
- User guide
- Developer guide
- Standards survey
- EDOM specification
- Validation specification
- Reference graph specification
- Quality report specification
- First real book workflow

## Releasing

Changes move `dev-daily` → `fitment` → `main`, and a release is published only after the owner approves it. See [docs/RELEASING.md](docs/RELEASING.md).
