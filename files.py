"""Turns uploaded files into something a model can read."""
import base64
import io

import pandas as pd
from docx import Document
from PIL import Image, ImageOps
from pypdf import PdfReader

IMAGE_TYPES = ["png", "jpg", "jpeg", "webp"]
TEXT_TYPES = ["txt", "md", "py", "ipynb", "json", "html", "css", "js", "java",
              "c", "cpp", "sql", "toml", "yaml", "yml", "log"]
ALL_TYPES = IMAGE_TYPES + TEXT_TYPES + ["pdf", "docx", "csv", "xlsx"]
MAX_CHARS = 30_000  # per file, to limit cost


def image_to_data_url(data: bytes) -> str:
    """Rotate, shrink and re-encode an image as a base64 JPEG."""
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGBA")
    img.thumbnail((1280, 1280))
    flat = Image.new("RGB", img.size, "white")
    flat.paste(img, mask=img.getchannel("A"))
    buf = io.BytesIO()
    flat.save(buf, format="JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def extract_text(name: str, data: bytes) -> str:
    """Return the text of a document, cut to MAX_CHARS."""
    ext = name.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    elif ext == "docx":
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            lines += [" | ".join(c.text for c in row.cells) for row in table.rows]
        text = "\n".join(lines)
    elif ext == "csv":
        text = data.decode("utf-8", errors="replace")
    elif ext == "xlsx":
        sheets = pd.read_excel(io.BytesIO(data), sheet_name=None)
        text = "\n\n".join(f"Sheet: {s}\n{df.to_csv(index=False)}" for s, df in sheets.items())
    else:
        text = data.decode("utf-8", errors="replace")

    if not text.strip():
        return "[No readable text found. A scanned PDF needs to be uploaded as images.]"
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + "\n[File cut off here: too long]"
    return text
