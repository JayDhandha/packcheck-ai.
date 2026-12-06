"""Command-line interface for PackCheck AI."""

import argparse
import json
import sys
from pathlib import Path

from packcheck.checker import inspect_pdf


def _parse_size(value: str) -> tuple[float, float]:
    try:
        width, height = value.lower().split("x", maxsplit=1)
        parsed = float(width), float(height)
        if parsed[0] <= 0 or parsed[1] <= 0:
            raise ValueError
        return parsed
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Expected a positive width x height in millimetres, e.g. 300x200"
        ) from exc


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="packcheck",
        description="Run basic PDF preflight checks on packaging artwork.",
    )
    parser.add_argument("pdf", help="Path to the PDF artwork.")
    parser.add_argument(
        "--expected-size",
        type=_parse_size,
        metavar="WIDTHxHEIGHT",
        help="Expected MediaBox size in millimetres, e.g. 300x200.",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=1.0,
        help="Allowed size difference in millimetres (default: 1.0).",
    )
    parser.add_argument(
        "--json",
        dest="json_path",
        metavar="REPORT.json",
        help="Write the full report to a JSON file.",
    )
    args = parser.parse_args()

    if args.tolerance < 0:
        parser.error("--tolerance cannot be negative")

    report = inspect_pdf(args.pdf, args.expected_size, args.tolerance)

    print("PackCheck AI — PDF preflight")
    print(f"File: {report['file']}")
    print(f"Status: {report['status']}")
    if "page_count" in report:
        print(f"Pages: {report['page_count']}")
    for page in report["pages"]:
        print(
            f"Page {page['page']}: {page['width_mm']:.2f} x "
            f"{page['height_mm']:.2f} mm"
        )
    for check in report["checks"]:
        print(f"[{check['status']}] {check['name']}: {check['message']}")

    if args.json_path:
        output = Path(args.json_path)
        output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"JSON report saved to: {output}")

    if report["status"] == "ERROR":
        sys.exit(2)
    if report["status"] == "WARNING":
        sys.exit(1)


if __name__ == "__main__":
    main()
