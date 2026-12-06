"""Core PDF preflight checks for PackCheck AI."""

from pathlib import Path
from typing import Any

from pypdf import PdfReader


PT_TO_MM = 25.4 / 72.0


def _page_size_mm(page: Any) -> tuple[float, float]:
    """Return the MediaBox width and height in millimetres."""
    box = page.mediabox
    width_pt = float(box.width)
    height_pt = float(box.height)
    return width_pt * PT_TO_MM, height_pt * PT_TO_MM


def inspect_pdf(
    pdf_path: str | Path,
    expected_size_mm: tuple[float, float] | None = None,
    tolerance_mm: float = 1.0,
) -> dict[str, Any]:
    """Inspect a PDF and return a JSON-serializable report.

    The expected size is (width_mm, height_mm). This checks MediaBox only;
    it does not infer trim, bleed, or finished-product dimensions.
    """
    path = Path(pdf_path)
    report: dict[str, Any] = {
        "tool": "PackCheck AI",
        "version": "0.1.0",
        "file": path.name,
        "status": "PASS",
        "checks": [],
        "pages": [],
        "metadata": {},
    }

    def add_check(name: str, status: str, message: str) -> None:
        report["checks"].append(
            {"name": name, "status": status, "message": message}
        )

    if not path.exists() or not path.is_file():
        report["status"] = "ERROR"
        add_check("file_exists", "ERROR", "The input file does not exist.")
        return report

    if path.suffix.lower() != ".pdf":
        report["status"] = "ERROR"
        add_check("file_type", "ERROR", "Input file must have a .pdf extension.")
        return report

    try:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            report["status"] = "ERROR"
            add_check("pdf_open", "ERROR", "Encrypted PDFs are not supported in this MVP.")
            return report

        page_count = len(reader.pages)
        report["page_count"] = page_count
        add_check("pdf_open", "PASS", "PDF opened successfully.")

        if page_count == 0:
            add_check("page_count", "ERROR", "The PDF contains no pages.")
            report["status"] = "ERROR"
            return report

        add_check("page_count", "PASS", f"Found {page_count} page(s).")

        for index, page in enumerate(reader.pages, start=1):
            width_mm, height_mm = _page_size_mm(page)
            text = page.extract_text() or ""
            page_info = {
                "page": index,
                "width_mm": round(width_mm, 2),
                "height_mm": round(height_mm, 2),
                "has_extractable_text": bool(text.strip()),
            }
            report["pages"].append(page_info)

            if expected_size_mm:
                expected_w, expected_h = expected_size_mm
                direct_match = (
                    abs(width_mm - expected_w) <= tolerance_mm
                    and abs(height_mm - expected_h) <= tolerance_mm
                )
                rotated_match = (
                    abs(width_mm - expected_h) <= tolerance_mm
                    and abs(height_mm - expected_w) <= tolerance_mm
                )
                if direct_match or rotated_match:
                    add_check(
                        f"page_{index}_size",
                        "PASS",
                        f"Page size matches expected {expected_w} x {expected_h} mm "
                        "(rotation accepted).",
                    )
                else:
                    add_check(
                        f"page_{index}_size",
                        "WARNING",
                        f"Page is {width_mm:.2f} x {height_mm:.2f} mm; expected "
                        f"{expected_w:.2f} x {expected_h:.2f} mm.",
                    )

            if text.strip():
                add_check(
                    f"page_{index}_text",
                    "PASS",
                    "Extractable text was found.",
                )
            else:
                add_check(
                    f"page_{index}_text",
                    "WARNING",
                    "No extractable text found. Artwork may be image-only or text may be outlined.",
                )

        metadata = reader.metadata
        if metadata:
            report["metadata"] = {
                str(key).lstrip("/"): str(value)
                for key, value in metadata.items()
                if value is not None
            }

        statuses = {item["status"] for item in report["checks"]}
        if "ERROR" in statuses:
            report["status"] = "ERROR"
        elif "WARNING" in statuses:
            report["status"] = "WARNING"

    except Exception as exc:  # Keep CLI reports useful for malformed PDFs.
        report["status"] = "ERROR"
        add_check("pdf_open", "ERROR", f"Could not read PDF: {exc}")

    return report
