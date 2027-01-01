# 🤖 AI-Powered Knowledge & Research Agent

An AI-powered research assistant that can understand user questions and intelligently use different tools such as document retrieval, web search, calculator, and general AI knowledge.

The system combines Retrieval-Augmented Generation (RAG), vector embeddings, ChromaDB, web search, and LLM-based answer generation into a multi-tool AI agent.

**Live app:** [Open AI Knowledge & Research Agent](https://ai-knowledge-research-agent-fkcymwk8q7eqbefsdnmzfj.streamlit.app/)

---

## 🚀 Features

### 📄 PDF Knowledge Base

- Upload PDF documents
- Extract text from PDFs
- Split documents into chunks
- Generate vector embeddings
- Store embeddings in ChromaDB
- Retrieve relevant document passages

### 🧠 Intelligent Agent

The agent determines which tool should be used based on the user's question.

Supported tools:

- RAG / document retrieval
- Web search
- Calculator
- General AI knowledge

### 🔀 Multi-Tool Reasoning

The agent can use more than one tool for a single question.

Example:

> According to my PDF, what is Retrieval-Augmented Generation, and what are the latest developments in RAG?

The agent can:

1. Search the uploaded PDF.
2. Detect the need for current information.
3. Perform web search.
4. Combine both results.
5. Generate a final answer.

### 💬 Conversation Awareness

The agent maintains conversation history and can contextualize follow-up questions.

Example:

> User: What is RAG?

> User: What are its advantages?

The second question can be interpreted using the previous conversation.

### 📚 Source Tracking

The application displays:

- Document name
- Page number
- Chunk number
- Retrieval distance
- Web source title
- Web source URL

Duplicate document sources are removed before displaying them.

### 📊 Document Management

Users can:

- Upload multiple PDFs
- See uploaded documents
- See page and chunk counts
- Prevent duplicate documents
- Remove documents from the knowledge base

### 🛡️ Error Handling

The application handles:

- Invalid PDFs
- Empty PDFs
- Missing API keys
- Web search failures
- API rate limits
- OpenRouter errors
- Empty knowledge bases
- Calculation errors

---

# 🏗️ Architecture

```text
                    ┌─────────────────┐
                    │   Streamlit UI  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │    AI Agent     │
                    └────────┬────────┘
                             │
             ┌───────────────┼───────────────┐
             │               │               │
             ▼               ▼               ▼
        ┌─────────┐    ┌───────────┐   ┌──────────┐
        │   RAG   │    │ Web Search│   │Calculator│
        └────┬────┘    └───────────┘   └──────────┘
             │
             ▼
       ┌─────────────┐
       │  ChromaDB   │
       └─────────────┘

                    ┌─────────────────┐
                    │  General LLM   │
                    └─────────────────┘

                             │
                             ▼
                    ┌─────────────────┐
                    │ Final Answer +  │
                    │    Sources      │
                    └─────────────────┘

🧰 Technologies Used
Technology	Purpose
Python	Core programming language
Streamlit	Web application interface
PyMuPDF	PDF text extraction
Sentence Transformers	Text embeddings
all-MiniLM-L6-v2	Embedding model
ChromaDB	Vector database
Tavily	Web search
OpenRouter	LLM access
Requests	API communication
python-dotenv	Environment variable management

ai-knowledge-research-agent/
│
├── app.py
├── index_documents.py
├── requirements.txt
├── README.md
├── .env
├── .gitignore
├── documents.json
│
├── data/
│   └── documents/
│
├── chroma_db/
│
└── src/
    ├── __init__.py
    ├── agent.py
    ├── chunker.py
    ├── document_loader.py
    ├── document_manager.py
    ├── embeddings.py
    ├── llm.py
    ├── retriever.py
    ├── tools.py
    └── vector_store.py

🧠 How the System Works
1. User uploads a PDF
The application receives the PDF through Streamlit.
2. Text extraction
PyMuPDF extracts text from each page.
3. Chunking
The extracted text is divided into smaller chunks.
4. Embedding generation
Sentence Transformers converts each chunk into a numerical vector.

The project uses:
all-MiniLM-L6-v2

5. Vector storage
The embeddings are stored locally in ChromaDB.
6. User asks a question
The agent analyzes the question.
7. Tool selection
The agent decides whether to use:
RAG
WEB
CALCULATOR
GENERAL

8. Tool execution
The selected tool produces relevant information.
9. Multi-tool workflow
If the question requires additional information, another tool can be executed.
10. Final answer
The collected information is passed to the LLM.

The LLM generates the final response.
11. Sources
The application displays the sources used to generate the answer.

🎯 Project Objectives
- Build an intelligent document question-answering system.
- Implement Retrieval-Augmented Generation.
- Integrate vector embeddings and vector search.
- Build a multi-tool AI agent.
- Integrate web search.
- Maintain conversation context.
- Provide transparent source information.
- Develop a practical AI research assistant.

🔮 Future Improvements
Possible future improvements include:
- Better semantic chunking
- Hybrid keyword + vector search
- Reranking models
- More advanced agent planning
- LangGraph-based orchestration
- Support for DOCX and TXT files
- OCR for scanned PDFs
- User authentication
- Cloud deployment
- Persistent cloud vector database
- Streaming LLM responses

👨‍💻 Author
Sachin Patel

Master of Computer Applications (MCA)

AI / Python / Data Analysis / Web Development
## Deploy on Streamlit Community Cloud

Create an app from this repository, using the `main` branch and `app.py` as the entry point. In the app settings, add both secrets:

```toml
OPENROUTER_API_KEY = "your-openrouter-key"
TAVILY_API_KEY = "your-tavily-key"
```

Use your actual key values in Streamlit's Secrets settings, never in GitHub. The app creates its ChromaDB database and document registry under `data/` at runtime. Community Cloud local storage is ephemeral, so uploaded documents and their index can be lost when the app restarts or redeploys. Uploaded documents are shared across visitors of the public app; do not upload sensitive files.

