import os

from src.document_loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import create_embeddings
from src.vector_store import collection


PDF_PATH = "data/documents/AI_Notes_RAG_Test.pdf"


print("Loading PDF...")

pages = load_pdf(PDF_PATH)

print("Pages loaded:", len(pages))


texts = []
metadatas = []


for page in pages:

    chunks = chunk_text(
        page["text"]
    )

    for chunk_number, chunk in enumerate(chunks):

        texts.append(chunk)

        metadatas.append({
            "source": "AI_Notes_RAG_Test.pdf",
            "page": page["page"],
            "chunk": chunk_number + 1
        })


print("Total chunks:", len(texts))

print("Creating embeddings...")

embeddings = create_embeddings(
    texts
)


ids = [
    f"AI_Notes_RAG_Test_chunk_{i}"
    for i in range(len(texts))
]


print("Storing in ChromaDB...")

collection.add(
    ids=ids,
    documents=texts,
    embeddings=embeddings,
    metadatas=metadatas
)


print("Done!")
print("Documents stored:", len(texts))