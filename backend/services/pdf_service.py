from io import BytesIO
from pathlib import Path

from backend.core.config import (
    TESSERACT_CMD,
    MAX_BYTES
)

from pypdf import PdfReader
from PIL import Image

import pymupdf
import pytesseract


def extract_pages(data):

    if len(data) > MAX_BYTES:
        raise ValueError("PDF exceeds 25 MiB.")

    if not data.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file.")

    reader = PdfReader(BytesIO(data))

    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are unsupported.")

    if len(reader.pages) > 500:
        raise ValueError("PDF exceeds 500 pages.")

    result = []

    with pymupdf.open(
        stream=data,
        filetype="pdf"
    ) as rendered:

        for index, page in enumerate(reader.pages):

            text = (page.extract_text() or "").strip()

            if len(text) < 30:

                if not Path(TESSERACT_CMD).is_file():
                    raise RuntimeError(
                        f"Tesseract not found: {TESSERACT_CMD}"
                    )

                pytesseract.pytesseract.tesseract_cmd = (
                    TESSERACT_CMD
                )

                pix = rendered[index].get_pixmap(
                    dpi=200,
                    colorspace=pymupdf.csRGB,
                    alpha=False
                )

                image = Image.frombytes(
                    "RGB",
                    (pix.width, pix.height),
                    pix.samples
                )

                recognized = pytesseract.image_to_string(
                    image,
                    lang="eng+deu",
                    timeout=90
                ).strip()

                if len(recognized) > len(text):
                    text = recognized

            if text:
                result.append((index + 1, text))

    if not result:
        raise ValueError("No readable text found.")

    return result