# PDF Compressor

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A lightweight, professional Python tool for compressing and flattening PDF files. Uses snapshot-based conversion to merge layers and significantly reduce file size while preserving readability and layout.

---

## Overview

PDF Compressor solves common PDF issues:
- **File size bloat** — Reduces PDF size by converting pages to optimized JPEG images
- **Layer complexity** — Flattens multiple layers into a single view (fixes missing data/rendering issues)
- **Storage optimization** — Ideal for archiving, sharing, or embedding PDFs in applications

---

## Features

| Feature | Description |
|--------|-------------|
| **Flatten & Compress** | Merges all layers and reduces PDF size via snapshot conversion |
| **Configurable Quality** | Adjust DPI and JPEG quality to balance size vs. output fidelity |
| **Layout Preservation** | Maintains original page dimensions and structure |
| **Progress Feedback** | Real-time processing status with file size metrics |

---

## Requirements

- **Python** 3.8 or higher  
- **PyMuPDF** (fitz) — see `requirements.txt`

---

## Installation

```bash
# Clone the repository
git clone https://github.com/mawkunnmyat/PDF-Compressor.git
cd PDF-Compressor

# Create virtual environment (recommended)
python -m venv myenv
source myenv/bin/activate   # On Windows: myenv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Usage

### Quick Start

1. Place your PDF file in the project directory.
2. Edit `flatten_pdf.py` and set `source` and `destination` in the `__main__` block.
3. Run:

```bash
python flatten_pdf.py
```

The script prints original size, new size, and reduction percentage.

### Customizing Input/Output

Edit the `__main__` block in `flatten_pdf.py`:

```python
if __name__ == "__main__":
    source = "your_input.pdf"
    destination = "your_output.pdf"
    
    if os.path.exists(source):
        compress_pdf_snapshot(source, destination, dpi=130, quality=60)
    else:
        print(f"File not found: {source}")
```

### Programmatic Use

```python
from flatten_pdf import compress_pdf_snapshot

compress_pdf_snapshot(
    input_path="input.pdf",
    output_path="output.pdf",
    dpi=130,      # 72=screen, 130=reading, lower=smaller file
    quality=60    # 1–100, lower=smaller file
)
```

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dpi` | 130 | Page resolution (72 = screen). Lower values reduce file size. |
| `quality` | 60 | JPEG quality (1–100). Lower values reduce file size. |

**Tips:**
- `dpi=96` — Strong size reduction, suitable for screen-only viewing
- `quality=50` or lower — Good for text-heavy documents with few graphics

---

## Example Output

```
Processing: input.pdf...
  - Snapshotting page 1 of 5...
  - Snapshotting page 2 of 5...
  ...

Done! Saved to: output.pdf
Original: 2048.00 KB
New:      512.00 KB
Reduction: 75.00%
```

---

## Project Structure

```
PDF-Compressor/
├── flatten_pdf.py      # Core compression logic
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── .gitignore
```

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

## Author

**mawkunnmyat** — [GitHub](https://github.com/mawkunnmyat)
