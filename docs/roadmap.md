<!--
SPDX-FileCopyrightText: 2026 Donovan Worrell

SPDX-License-Identifier: Apache-2.0
Catalyst-File-ID: urn:uuid:3a4c993b-6215-4b40-9dcc-a2417a9f9178
-->

# Roadmap

The [README](../README.md#project-status) says what is supported today and what is
experimental.

## 0.1.0 Foundation (in the code, not yet released)

- CLI with init, import, build, check, report and doctor commands.
- `edt.toml` project configuration, with `book.yaml` still read.
- Canonical EDOM to Markdown, HTML and three reports: the supported output profile.
- Markdown chapters to HTML.
- Glossary and index summary generation.
- Minimal accessibility checks.
- CI tests, and one example with retained results.

## Before 1.0

- Displayed equations as MathML in HTML built from EDOM.
- MathML with real structure instead of LaTeX text.
- Links from resolved references to their targets.
- One retained end-to-end result each for PDF import, DOCX and EPUB, or a decision to
  leave them out of 1.0.
- Incremental builds used by `edt build`.

## Later

- PDF export.
- Plugins from outside this repository.
- Profile-driven semantics.
