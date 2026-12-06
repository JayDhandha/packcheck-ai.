# PackCheck AI

**Catch print errors before they become costly mistakes.**

PackCheck AI is an open-source, early-stage PDF preflight checker for packaging artwork. This MVP checks PDF readability, page dimensions, page count, text presence, and basic document metadata, then creates a JSON inspection report.

> **Important:** This is an initial validation tool, not a certified prepress/RIP system. It does not yet guarantee barcode readability, Pantone accuracy, ink coverage, trapping, bleed, or print readiness. Always verify production artwork with your printer's approved workflow.

## Features

- Validate that a PDF can be opened and read.
- Inspect page dimensions in millimetres.
- Compare page dimensions against an optional expected size.
- Flag empty pages and PDFs with no extractable text.
- Report page count and basic PDF metadata.
- Export machine-readable JSON reports.
- Run locally; files are not uploaded to a server.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/YOUR-USERNAME/packcheck-ai.git
cd packcheck-ai
python -m venv .venv
```

Activate the environment:

```bash
# Windows
.venv\\Scripts\\activate

# macOS / Linux
source .venv/bin/activate
```

Install:

```bash
pip install -e ".[dev]"
```

Inspect a PDF:

```bash
packcheck artwork.pdf
```

Compare against an expected page size (width x height, in mm):

```bash
packcheck artwork.pdf --expected-size 300x200
```

Save a JSON report:

```bash
packcheck artwork.pdf --json report.json
```

## Example output

```text
PackCheck AI — PDF preflight
File: sample-artwork.pdf
Pages: 1
Page 1: 300.00 x 200.00 mm
Status: WARNING
- No extractable text found. Artwork may be image-only or text may be outlined.
```

## Development

```bash
pytest
```

## Roadmap

- [ ] Barcode detection and validation.
- [ ] RGB/CMYK/spot-colour inspection.
- [ ] Font embedding and missing-font checks.
- [ ] Bleed and trim-box validation.
- [ ] Configurable packaging/prepress profiles.
- [ ] Web dashboard and downloadable reports.
- [ ] Claude Agent Skill for explaining inspection reports.

## Contributing

Issues and pull requests are welcome. Please include a small, non-confidential sample PDF or a reproducible test case when reporting a bug. Do not upload customer-confidential artwork.

## License

MIT. See [LICENSE](LICENSE).
