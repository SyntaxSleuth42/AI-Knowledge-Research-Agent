from src.retriever import retrieve_documents
from src.llm import generate_answer


question = "What is problem 12?"


# Retrieve relevant chunks
results = retrieve_documents(question, top_k=3)


# Get retrieved documents
documents = results["documents"][0]

# Get metadata for those documents
metadatas = results["metadatas"][0]


# Combine retrieved chunks into context
context_parts = []

for document, metadata in zip(documents, metadatas):

    source = metadata["source"]
    page = metadata["page"]

    context_parts.append(
        f"[Source: {source}, Page {page}]\n"
        f"{document}"
    )


context = "\n\n".join(context_parts)


# Generate answer
answer = generate_answer(question, context)


print("\nQuestion:")
print(question)

print("\nAnswer:")
print(answer)


print("\nSources:")

for metadata in metadatas:

    print(
        f"- {metadata['source']} "
        f"(Page {metadata['page']}, "
        f"Chunk {metadata['chunk']})"
    )