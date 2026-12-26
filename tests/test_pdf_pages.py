import shutil
from pathlib import Path

import pytest

from edt.pdf_pages import extract_pdf_pages, page_image_path, pdftoppm_args
from edt.tesseract_ocr import TesseractOcrEngine


def test_page_image_path_is_padded():
    path = page_image_path(Path("out"), 3)
    assert str(path).endswith("page-0003.png")


def test_pdftoppm_args_contains_page_range():
    args = pdftoppm_args(Path("book.pdf"), Path("out/page"), 2, 4)
    assert "-f" in args
    assert "2" in args
    assert "4" in args
    assert "-gray" in args


def test_extract_pdf_pages_returns_page_models(tmp_path, monkeypatch):
    calls = []

    def fake_run(args, check):
        calls.append(args)

    monkeypatch.setattr("edt.pdf_pages.subprocess.run", fake_run)
    pages = extract_pdf_pages(Path("book.pdf"), tmp_path, 1, 2)
    assert len(pages) == 2
    assert calls


def _pdf_with_yellow_boxes(path):
    """One A5 page: plain text, then a warning on yellow, like a workshop manual."""
    lines = ["The bolts are tightened in the order shown.", "See the specification for the values."]
    warning = ["WARNING! Never file the bearing caps.", "Tighten the housing screws to 22 Nm."]
    content = "BT /F1 11 Tf 40 520 Td 16 TL " + " ".join(f"({line}) Tj T*" for line in lines) + " ET\n"
    content += "1 1 0 rg 38 398 300 38 re f 0 g\n"
    content += "BT /F1 11 Tf 40 422 Td 16 TL " + " ".join(f"({line}) Tj T*" for line in warning) + " ET\n"
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 420 595] /Contents 4 0 R "
        "/Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(content)} >>\nstream\n{content}endstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
    ]
    data = "%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(data))
        data += f"{number} 0 obj\n{body}\nendobj\n"
    start = len(data)
    data += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    data += "".join(f"{offset:010d} 00000 n \n" for offset in offsets)
    data += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n"
    path.write_text(data, encoding="ascii")


@pytest.mark.skipif(
    not (shutil.which("pdftoppm") and shutil.which("tesseract")),
    reason="needs pdftoppm and tesseract",
)
def test_text_on_a_yellow_box_reaches_ocr(tmp_path):
    source = tmp_path / "manual.pdf"
    _pdf_with_yellow_boxes(source)
    [page] = extract_pdf_pages(source, tmp_path / "pages", 1, 1)
    text = "\n".join(block.text for block in TesseractOcrEngine().recognize_image(page.image_path).blocks)
    assert "bolts are tightened" in text
    assert "Never file the bearing caps" in text
    assert "22 Nm" in text
