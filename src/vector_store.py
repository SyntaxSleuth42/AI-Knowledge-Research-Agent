import os
from pathlib import Path

import chromadb

DATA_DIR = Path(os.getenv("APP_DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
CHROMA_DIR = Path(os.getenv("CHROMA_DB_DIR", DATA_DIR / "chroma_db"))
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)


collection = client.get_or_create_collection(
    name="documents"
)
