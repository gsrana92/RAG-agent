"""Step 3: load PDFs -> split into chunks -> embed -> store in ChromaDB.

Run:  python -m app.ingestion.ingest            (add/update)
      python -m app.ingestion.ingest --reset    (delete the DB and rebuild)
"""

import argparse
import hashlib
import logging
import shutil
from pathlib import Path


from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings
from app.retrieval import get_vectorstore

# pypdf prints harmless font warnings for some symbol fonts; hide them
logging.getLogger("pypdf").setLevel(logging.ERROR)


def load_pdfs(pdf_dir: Path) -> list[Document]:
    """Load every PDF in pdf_dir: one Document per page."""
    docs: list[Document] = []
    for pdf_path in sorted(pdf_dir.glob("*.pdf")):
        pages = PyPDFLoader(str(pdf_path)).load()
        for page in pages:
            page.metadata["source"] = pdf_path.name # short name for citations
            page.metadata["page_number"] = page.metadata.get("page", 0) + 1 # 1 -based
        pages = [p for p in pages if p.page_content.strip()] # drop empty pages
        print(f"Loaded {pdf_path.name}: {len(pages)} pages with text")
        docs.extend(pages)
    return docs

def split_documents(docs: list[Document]) -> list[Document]:
    """Cut pages into overlapping chunks"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        add_start_index=True, # adds metadata["start_index"]
    )
    
    return splitter.split_documents(docs)

def make_chunk_id(chunk: Document) -> str:
    """Same chunk -> same ID every run, so re-ingesting never duplicates."""
    m = chunk.metadata
    key = f"{m['source']}|{m['page_number']}|{m['start_index']}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:32]

def store_chunks(chunks: list[Document], batch_size: int = 256) -> int:
    """Embed and upsert chunks in batches. Returns the collection size."""
    vectorstore = get_vectorstore()
    ids = [make_chunk_id(c) for c in chunks]
    for start in range(0, len(chunks), batch_size):
        end = start + batch_size
        vectorstore.add_documents(chunks[start:end], ids=ids[start:end])
        print(f"  embedded + stored {min(end, len(chunks))}/{len(chunks)}")
    return len(vectorstore.get(include=[])["ids"])

def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest PDFs into ChromaDB")
    parser.add_argument("--reset", action="store_true", help="delete the DB first")
    args = parser.parse_args()
    
    if args.reset and settings.chroma_dir.exists():
        shutil.rmtree(settings.chroma_dir)
        print(f"Deleted {settings.chroma_dir}")
        
    docs = load_pdfs(settings.pdf_dir)
    if not docs:
        print(f"No PDFs found in {settings.pdf_dir}")
        return
    
    chunks = split_documents(docs)
    avg = sum(len(c.page_content) for c in chunks) // len(chunks)
    print(f"Split {len(docs)} pages into {len(chunks)} chunks (avg {avg} chars)")
    
    # Peek at one chunk so you SEE what hets stored
    sample = chunks[len(chunks) // 2]
    print("\n--- sample chunk ---")
    print("metadata:", sample.metadata)
    print(sample.page_content[:300], "...\n")
    
    total = store_chunks(chunks)
    
    print(f"\nDone. Collection '{settings.collection_name}' now holds {total} chunks.")


if __name__ == "__main__":
    main()
