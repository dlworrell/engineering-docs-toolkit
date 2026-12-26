from dataclasses import dataclass
from pathlib import Path

from .hash_cache import hash_file


@dataclass
class PdfImportResult:
    source: Path
    output: Path
    pages: int = 0
    fingerprint: str = ""


def import_pdf(source: Path, output: Path, source_label: str | None = None) -> PdfImportResult:
    output.mkdir(parents=True, exist_ok=True)
    fingerprint = hash_file(source, "sha256") if source.exists() else "missing"
    notes = output / "import-notes.md"
    label = source_label or str(source)
    notes.write_text(f"# PDF Import Notes\n\nSource: {label}\nSHA-256: {fingerprint}\n", encoding="utf-8")
    return PdfImportResult(source=source, output=output, fingerprint=fingerprint)
