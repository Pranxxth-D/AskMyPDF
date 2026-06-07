import fitz  # PyMuPDF


def load_pdf(file_bytes: bytes, filename: str) -> list[dict]:
    """
    Extract text chunks from a PDF file.
    Returns a list of dicts: {text, page, source}
    """
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    chunks = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text().strip()

        if not text:
            continue

        # Split long pages into smaller chunks (~500 chars each)
        for chunk in split_text(text, chunk_size=500, overlap=50):
            chunks.append({
                "text": chunk,
                "page": page_num + 1,
                "source": filename,
            })

    doc.close()
    return chunks


def split_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks by character count."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks
