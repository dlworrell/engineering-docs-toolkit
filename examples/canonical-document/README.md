<!--
SPDX-FileCopyrightText: 2026 Donovan Worrell

SPDX-License-Identifier: Apache-2.0
-->

# Example: the supported output profile

One short document goes in as canonical EDOM (`document.edom.json`). Markdown, HTML,
and the validation, reference and quality reports come out. The results are kept in
`expected/`, with their SHA-256 digests in `SHA256SUMS`.

## Run it again

You need Python 3.11 or later and nothing else. From a clean checkout of the
repository:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
work=$(mktemp -d)
mkdir -p "$work/output/import/edom"
cp examples/canonical-document/edt.toml "$work/"
cp examples/canonical-document/document.edom.json "$work/output/import/edom/canonical-document.edom.json"
edt=$PWD/.venv/bin/edt
expected=$PWD/examples/canonical-document/expected
cd "$work" && "$edt" build && "$edt" check
diff output/book.md "$expected/book.md"
diff output/book.html "$expected/book.html"
for report in reports/document/*; do diff "$report" "$expected/${report##*/}"; done
```

`edt check` and the comparisons print nothing when everything matches.
`python -m pytest tests/test_canonical_example.py` does the same comparison and also
checks the digests.

## What a refusal looks like

EDT reads Markdown and PDF sources. Add a Word file to `edt.toml`:

```toml
[[sources]]
id = "manual"
type = "docx"
path = "manual.docx"
```

`edt build` writes nothing, prints this, and exits with code 2:

```text
edt: sources[1].type must be one of: markdown, pdf; got docx
```

## What this does not show

- It starts from EDOM written by hand. It says nothing about how well EDT reads a PDF
  or a scan.
- In the HTML, a displayed equation is plain text (`c^2 = a^2 + b^2`), not MathML.
  Mathematics between dollar signs becomes a MathML element that holds the LaTeX
  text, not its structure. Neither is enough for a screen reader to move through an
  equation.
- "Theorem 1" and "Equation (1)" are not links in the output. The reference report
  checks that their targets exist.
- `output/build-manifest.json` holds the folder's full path, so it differs between
  machines and is not kept here.
- A quality score of 100 means that EDT's own rules found nothing. It is not an
  accessibility or conformance result.
