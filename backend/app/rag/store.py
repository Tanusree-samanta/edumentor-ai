from pathlib import Path

import chromadb
from pypdf import PdfReader


def collection():
    return chromadb.PersistentClient(path="data/chroma").get_or_create_collection("notes")


def ingest(path: Path) -> int:
    ids, texts, pages = [], [], []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        text = page.extract_text() or ""
        for start in range(0, len(text), 700):
            chunk = text[start:start + 800].strip()  # 100 characters overlap
            if chunk:
                ids.append(f"{path.name}-{number}-{start}")
                texts.append(chunk)
                pages.append({"file": path.name, "page": number})
    if ids:
        collection().upsert(ids=ids, documents=texts, metadatas=pages)
    return len(ids)


def search(question: str) -> list[tuple[str, dict]]:
    found = collection().query(query_texts=[question], n_results=4)
    return list(zip(found["documents"][0], found["metadatas"][0]))