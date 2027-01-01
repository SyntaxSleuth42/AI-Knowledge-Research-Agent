import json
import os
from pathlib import Path


DATA_DIR = Path(os.getenv("APP_DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DOCUMENTS_FILE = DATA_DIR / "documents.json"


def load_documents():
    """
    Load registered documents from documents.json.
    """

    if not os.path.exists(DOCUMENTS_FILE):
        return []

    try:

        with open(
            DOCUMENTS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return []


def save_documents(documents):
    """
    Save registered documents.
    """

    with open(
        DOCUMENTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            documents,
            file,
            indent=4
        )


def document_exists(filename):
    """
    Check whether a document is already registered.
    """

    documents = load_documents()

    for document in documents:

        if document["filename"] == filename:
            return True

    return False


def add_document(
    filename,
    pages,
    chunks
):
    """
    Register a newly processed document.
    """

    documents = load_documents()

    documents.append({
        "filename": filename,
        "pages": pages,
        "chunks": chunks
    })

    save_documents(documents)


def remove_document(filename):
    """
    Remove a document from the document registry.
    """

    documents = load_documents()

    updated_documents = [
        document
        for document in documents
        if document["filename"] != filename
    ]

    save_documents(updated_documents)


def get_document_count():
    """
    Return number of registered documents.
    """

    return len(load_documents())
