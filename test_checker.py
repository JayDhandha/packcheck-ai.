from pypdf import PdfWriter

from packcheck.checker import inspect_pdf


def make_pdf(path, width=300, height=200):
    writer = PdfWriter()
    writer.add_blank_page(width=width * 72 / 25.4, height=height * 72 / 25.4)
    with path.open("wb") as handle:
        writer.write(handle)


def test_detects_pdf_and_page_dimensions(tmp_path):
    pdf = tmp_path / "artwork.pdf"
    make_pdf(pdf)
    report = inspect_pdf(pdf, expected_size_mm=(300, 200))
    assert report["status"] == "WARNING"  # Blank page has no extractable text.
    assert report["page_count"] == 1
    assert abs(report["pages"][0]["width_mm"] - 300) < 0.1
    assert any(check["name"] == "page_1_size" and check["status"] == "PASS"
               for check in report["checks"])


def test_missing_file_returns_error(tmp_path):
    report = inspect_pdf(tmp_path / "missing.pdf")
    assert report["status"] == "ERROR"
