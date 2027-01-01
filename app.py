import streamlit as st
import tempfile
import os
from pathlib import Path

from src.agent import agent
from src.document_loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import create_embeddings
from src.vector_store import collection

from src.document_manager import (
    load_documents,
    document_exists,
    add_document,
    remove_document
)


# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🤖",
    layout="wide"
)


def configure_secrets():
    """Expose Streamlit Cloud secrets to modules using environment variables."""
    for key in ("OPENROUTER_API_KEY", "TAVILY_API_KEY"):
        if key not in os.environ:
            try:
                value = st.secrets.get(key)
            except Exception:
                value = None
            if value:
                os.environ[key] = str(value)


configure_secrets()


# ==========================================
# SESSION STATE
# ==========================================

if "chat_history" not in st.session_state:

    st.session_state.chat_history = []


# ==========================================
# HEADER
# ==========================================

st.title(
    "🤖 AI-Powered Knowledge & Research Agent"
)

st.write(
    "Upload documents and ask questions. "
    "The AI agent intelligently decides whether to use "
    "your documents, web search, calculator, or general AI knowledge."
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header(
        "📄 Document Management"
    )

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if st.button(
            "⚙️ Process PDF",
            use_container_width=True
        ):

            if document_exists(
                uploaded_file.name
            ):

                st.warning(
                    "This document has already been processed."
                )

            else:

                try:

                    with st.spinner(
                        "Processing PDF..."
                    ):

                        # ------------------------------
                        # Temporary file
                        # ------------------------------

                        temp_path = None
                        with tempfile.NamedTemporaryFile(
                            delete=False,
                            suffix=".pdf"
                        ) as temp_file:

                            temp_file.write(
                                uploaded_file.getbuffer()
                            )

                            temp_path = temp_file.name

                        # ------------------------------
                        # Extract PDF text
                        # ------------------------------

                        pages = load_pdf(
                            temp_path
                        )

                        if not pages:

                            raise ValueError(
                                "No readable text was found "
                                "in this PDF."
                            )

                        # ------------------------------
                        # Chunk document
                        # ------------------------------

                        texts = []

                        metadatas = []

                        for page in pages:

                            chunks = chunk_text(
                                page["text"]
                            )

                            for (
                                chunk_number,
                                chunk
                            ) in enumerate(chunks):

                                texts.append(
                                    chunk
                                )

                                metadatas.append({

                                    "source":
                                        uploaded_file.name,

                                    "page":
                                        page["page"],

                                    "chunk":
                                        chunk_number + 1

                                })

                        if not texts:

                            raise ValueError(
                                "The PDF did not contain "
                                "usable text."
                            )

                        # ------------------------------
                        # Generate embeddings
                        # ------------------------------

                        embeddings = create_embeddings(
                            texts
                        )

                        # ------------------------------
                        # Store in ChromaDB
                        # ------------------------------

                        ids = [

                            f"{uploaded_file.name}"
                            f"_chunk_{i}"

                            for i in range(
                                len(texts)
                            )

                        ]

                        collection.add(

                            ids=ids,

                            documents=texts,

                            embeddings=embeddings,

                            metadatas=metadatas

                        )

                        # ------------------------------
                        # Register document
                        # ------------------------------

                        add_document(

                            uploaded_file.name,

                            len(pages),

                            len(texts)

                        )

                        os.remove(temp_path)
                        temp_path = None

                    st.success(
                        "PDF processed successfully!"
                    )

                except Exception as error:

                    if temp_path:

                        if os.path.exists(
                            temp_path
                        ):

                            os.remove(
                                temp_path
                            )

                    st.error(
                        f"PDF processing failed: {error}"
                    )

    st.divider()

    # ==========================================
    # DOCUMENT LIST
    # ==========================================

    st.subheader(
        "📚 Uploaded Documents"
    )

    documents = load_documents()

    if not documents:

        st.info(
            "No documents uploaded yet."
        )

    else:

        for document in documents:

            with st.container():

                st.write(
                    f"📄 **{document['filename']}**"
                )

                st.caption(
                    f"{document['pages']} pages • "
                    f"{document['chunks']} chunks"
                )

                if st.button(
                    "🗑️ Remove",
                    key=f"remove_{document['filename']}",
                    use_container_width=True
                ):

                    try:

                        collection.delete(
                            where={
                                "source":
                                    document["filename"]
                            }
                        )

                        remove_document(
                            document["filename"]
                        )

                        st.success(
                            "Document removed."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Could not remove document: {error}"
                        )

                st.divider()

    # ==========================================
    # CHAT MANAGEMENT
    # ==========================================

    st.subheader(
        "💬 Conversation"
    )

    if st.button(
        "🧹 Clear Conversation",
        use_container_width=True
    ):

        st.session_state.chat_history = []

        st.success(
            "Conversation cleared."
        )

        st.rerun()


# ==========================================
# MAIN QUESTION AREA
# ==========================================

st.subheader(
    "Ask the AI Agent"
)

question = st.text_input(
    "Your question",
    placeholder=(
        "Example: According to my PDF, "
        "what is Retrieval-Augmented Generation?"
    )
)


if st.button(
    "🚀 Ask AI",
    use_container_width=True
):

    if not question.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        try:

            with st.spinner(
                "🤖 AI agent is analyzing your question..."
            ):

                (
                    answer,
                    tools,
                    sources,
                    activity
                ) = agent(
                    question,
                    st.session_state.chat_history
                )

            # --------------------------------------
            # SAVE CONVERSATION
            # --------------------------------------

            st.session_state.chat_history.append({

                "question":
                    question,

                "answer":
                    answer,

                "tools":
                    tools,

                "sources":
                    sources

            })

            # ======================================
            # ANSWER
            # ======================================

            st.subheader(
                "💡 Answer"
            )

            st.write(
                answer
            )

            # ======================================
            # AGENT ACTIVITY
            # ======================================

            with st.expander(
                "🤖 Agent Activity",
                expanded=True
            ):

                for step in activity:

                    st.write(
                        f"✓ {step}"
                    )

            # ======================================
            # TOOLS
            # ======================================

            st.subheader(
                "🔧 Tools Used"
            )

            if isinstance(
                tools,
                list
            ) and tools:

                st.info(
                    " → ".join(tools)
                )

            else:

                st.info(
                    "General AI"
                )

            # ======================================
            # SOURCES
            # ======================================

            st.subheader(
                "📚 Sources"
            )

            if not sources:

                st.caption(
                    "No external or document sources were used."
                )

            else:

                for i, source in enumerate(
                    sources,
                    start=1
                ):

                    # ------------------------------
                    # RAG SOURCE
                    # ------------------------------

                    if "page" in source:

                        title = source.get(
                            "title",
                            "Document"
                        )

                        page = source.get(
                            "page",
                            "Unknown"
                        )

                        chunk = source.get(
                            "chunk",
                            "Unknown"
                        )

                        distance = source.get(
                            "distance"
                        )

                        st.write(
                            f"**{i}. 📄 {title}**"
                        )

                        st.caption(
                            f"RAG • Page {page} • "
                            f"Chunk {chunk}"
                        )

                        if distance is not None:

                            st.caption(
                                f"Relevance distance: "
                                f"{distance:.4f}"
                            )

                    # ------------------------------
                    # WEB SOURCE
                    # ------------------------------

                    elif "url" in source:

                        title = source.get(
                            "title",
                            "Web Source"
                        )

                        url = source.get(
                            "url",
                            ""
                        )

                        st.write(
                            f"**{i}. 🌐 {title}**"
                        )

                        if url:

                            st.markdown(
                                f"[Open source]({url})"
                            )

                    st.divider()

        except Exception as error:

            st.error(
                "The AI agent encountered an error."
            )

            st.error(str(error))


# ==========================================
# CONVERSATION HISTORY
# ==========================================

st.divider()

st.subheader(
    "💬 Conversation History"
)

if not st.session_state.chat_history:

    st.caption(
        "No conversation yet."
    )

else:

    for index, chat in enumerate(
        st.session_state.chat_history,
        start=1
    ):

        with st.expander(
            f"Question {index}: "
            f"{chat['question']}"
        ):

            st.markdown(
                f"**You:** {chat['question']}"
            )

            st.markdown(
                f"**AI:** {chat['answer']}"
            )

            tools = chat.get(
                "tools",
                []
            )

            if isinstance(
                tools,
                list
            ) and tools:

                st.caption(
                    "Tools used: "
                    + " → ".join(tools)
                )
