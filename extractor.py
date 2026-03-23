import io
import docx
import pdfplumber

IMAGE_MIME = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
}


def extract_text(file_bytes: bytes, ext: str) -> dict:
    """
    Extract text for text-based files.
    For image files, return bytes + mime_type so analyzer can use vision mode.
    """
    ext = (ext or "").lower().strip()

    try:
        if ext == "pdf":
            return _extract_pdf(file_bytes)
        if ext == "docx":
            return _extract_docx(file_bytes)
        if ext == "txt":
            return _extract_txt(file_bytes)
        if ext in IMAGE_MIME:
            return _extract_image_payload(file_bytes, ext)

        return {"success": False, "error": f"Unsupported extension: {ext}"}
    except Exception as e:
        return {"success": False, "error": f"Extraction failed: {e}"}


def _extract_pdf(file_bytes: bytes) -> dict:
    pages = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages.append(text)

    full_text = "\n".join(pages).strip()
    if not full_text:
        return {
            "success": False,
            "error": "Could not extract text from PDF. It may be a scanned image - try uploading as JPG/PNG.",
        }

    return {"success": True, "text": full_text}


def _extract_docx(file_bytes: bytes) -> dict:
    doc = docx.Document(io.BytesIO(file_bytes))
    lines = [p.text for p in doc.paragraphs if p.text.strip()]
    full_text = "\n".join(lines).strip()

    if not full_text:
        return {"success": False, "error": "DOCX file appears to be empty."}

    return {"success": True, "text": full_text}


def _extract_txt(file_bytes: bytes) -> dict:
    try:
        text = file_bytes.decode("utf-8").strip()
    except UnicodeDecodeError:
        text = file_bytes.decode("latin-1").strip()

    if not text:
        return {"success": False, "error": "Text file is empty."}

    return {"success": True, "text": text}


def _extract_image_payload(file_bytes: bytes, ext: str) -> dict:
    return {
        "success": True,
        "image_bytes": file_bytes,
        "mime_type": IMAGE_MIME[ext],
        "text": None,
    }