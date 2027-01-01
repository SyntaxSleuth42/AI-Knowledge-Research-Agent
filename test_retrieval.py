from src.retriever import retrieve_documents


question = "What is Retrieval-Augmented Generation?"

print("\nQUESTION:")
print(question)

results = retrieve_documents(
    question,
    top_k=3
)

print("\n" + "=" * 60)

for i, (document, metadata, distance) in enumerate(
    zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ),
    start=1
):

    print(f"\nRESULT {i}")
    print("-" * 60)

    print("Document:", metadata["source"])
    print("Page:", metadata["page"])
    print("Chunk:", metadata["chunk"])
    print("Distance:", distance)

    print("\nText:")
    print(document)