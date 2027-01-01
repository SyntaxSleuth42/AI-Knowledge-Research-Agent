from src.embeddings import create_embeddings
from src.vector_store import collection


def retrieve_documents(
    query,
    top_k=3
):

    if collection.count() == 0:

        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    query_embedding = create_embeddings(
        [query]
    )[0]

    results = collection.query(

        query_embeddings=[
            query_embedding
        ],

        n_results=min(
            top_k,
            collection.count()
        ),

        include=[
            "documents",
            "metadatas",
            "distances"
        ]

    )

    return results