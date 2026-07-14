"""Turn word-level page data into overlapping, page-bounded text chunks.

Design choice: a chunk never spans two pages. That guarantees every chunk maps
to a single page and a single bounding box, which is exactly what a citation
needs. The trade-off (a slightly short final chunk per page) is negligible.
"""

from typing import List


def build_chunks(pages: List[dict], chunk_words: int, overlap: int) -> List[dict]:
    """Return a list of chunks:

        {"page": int, "text": str, "bbox": [x0, y0, x1, y1]}

    The bbox is the union of the word boxes in the chunk — i.e. the region on
    the page the chunk covers, used to draw the highlight in the viewer.
    """
    step = max(1, chunk_words - overlap)
    chunks: List[dict] = []

    for page in pages:
        words = page["words"]
        if not words:
            continue

        start = 0
        while start < len(words):
            window = words[start : start + chunk_words]
            if not window:
                break

            text = " ".join(w["text"] for w in window)
            x0 = min(w["bbox"][0] for w in window)
            y0 = min(w["bbox"][1] for w in window)
            x1 = max(w["bbox"][2] for w in window)
            y1 = max(w["bbox"][3] for w in window)

            chunks.append(
                {
                    "page": page["page"],
                    "text": text,
                    "bbox": [x0, y0, x1, y1],
                }
            )

            if start + chunk_words >= len(words):
                break
            start += step

    return chunks
