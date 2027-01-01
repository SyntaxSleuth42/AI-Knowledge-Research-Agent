from src.document_loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import create_embeddings
from src.vector_store import collection


PDF_PATH = "data/documents/AI_Notes.pdf"


# 1. Load PDF
pages = load_pdf(PDF_PATH)

print("Pages loaded:", len(pages))


# 2. Create chunks
texts = []
metadatas = []

for page in pages:

    chunks = chunk_text(page["text"])

    for chunk_number, chunk in enumerate(chunks):

        texts.append(chunk)

        metadatas.append({
            "source": "AI_Notes.pdf",
            "page": page["page"],
            "chunk": chunk_number + 1
        })


print("Chunks created:", len(texts))


# 3. Create embeddings
embeddings = create_embeddings(texts)

print("Embeddings created:", len(embeddings))


# 4. Store everything in ChromaDB
ids = [
    f"chunk_{i}"
    for i in range(len(texts))
]

collection.add(
    ids=ids,
    documents=texts,
    embeddings=embeddings,
    metadatas=metadatas
)


print("Documents successfully stored in ChromaDB!")