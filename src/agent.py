from src.retriever import retrieve_documents

from src.tools import (
    calculator,
    web_search
)

from src.llm import (
    generate_answer,
    generate_general_answer,
    contextualize_question
)


# ==========================================
# QUESTION DETECTION
# ==========================================

def detect_document_question(question):

    question_lower = question.lower()

    document_keywords = [
        "according to my pdf",
        "according to the pdf",
        "according to my document",
        "according to the document",
        "in my pdf",
        "in the pdf",
        "from my pdf",
        "from the pdf",
        "from my document",
        "in my document",
        "uploaded document",
        "uploaded pdf"
    ]

    return any(
        keyword in question_lower
        for keyword in document_keywords
    )


def detect_simple_calculation(question):

    question_lower = question.lower()

    calculation_keywords = [
        "calculate",
        "what is",
        "solve",
        "compute"
    ]

    mathematical_symbols = [
        "+",
        "-",
        "*",
        "/",
        "%",
        "(",
        ")"
    ]

    has_keyword = any(
        keyword in question_lower
        for keyword in calculation_keywords
    )

    has_symbol = any(
        symbol in question
        for symbol in mathematical_symbols
    )

    has_number = any(
        char.isdigit()
        for char in question
    )

    return (
        has_keyword
        and has_number
        and has_symbol
    )


def detect_web_question(question):

    question_lower = question.lower()

    web_keywords = [
        "latest",
        "recent",
        "today",
        "current",
        "news",
        "new developments",
        "recent developments",
        "what is happening",
        "internet",
        "online"
    ]

    return any(
        keyword in question_lower
        for keyword in web_keywords
    )


# ==========================================
# TOOL SELECTION
# ==========================================

def choose_tool(
    question,
    tools_used=None
):

    if tools_used is None:
        tools_used = []

    # Document question gets highest priority.
    if (
        detect_document_question(question)
        and "RAG" not in tools_used
    ):

        return "RAG"

    # Calculator comes next.
    if (
        detect_simple_calculation(question)
        and "CALCULATOR" not in tools_used
    ):

        return "CALCULATOR"

    # Current/web information.
    if (
        detect_web_question(question)
        and "WEB" not in tools_used
    ):

        return "WEB"

    # General knowledge fallback.
    return "GENERAL"


# ==========================================
# CALCULATOR
# ==========================================

def extract_expression(question):

    allowed_characters = (
        "0123456789+-*/().% "
    )

    expression = "".join(
        char
        for char in question
        if char in allowed_characters
    )

    return expression.strip()


# ==========================================
# TOOL EXECUTION
# ==========================================

def execute_tool(
    tool,
    question
):

    if tool == "RAG":

        return retrieve_documents(
            question,
            top_k=3
        )

    if tool == "CALCULATOR":

        expression = extract_expression(
            question
        )

        return calculator(
            expression
        )

    if tool == "WEB":

        return web_search(
            question
        )

    if tool == "GENERAL":

        return generate_general_answer(
            question
        )

    return None


# ==========================================
# SOURCE EXTRACTION
# ==========================================

def extract_rag_sources(results):

    sources = []

    documents = results.get(
        "documents",
        [[]]
    )[0]

    metadatas = results.get(
        "metadatas",
        [[]]
    )[0]

    distances = results.get(
        "distances",
        [[]]
    )[0]

    for i in range(len(documents)):

        metadata = metadatas[i]

        sources.append({

            "title": metadata.get(
                "source",
                "Document"
            ),

            "page": metadata.get(
                "page",
                "Unknown"
            ),

            "chunk": metadata.get(
                "chunk",
                "Unknown"
            ),

            "distance": distances[i]

        })

    return sources


def extract_web_sources(results):

    sources = []

    web_results = results.get(
        "results",
        []
    )

    for result in web_results:

        sources.append({

            "title": result.get(
                "title",
                "Web Source"
            ),

            "url": result.get(
                "url",
                ""
            )

        })

    return sources


def clean_sources(sources):

    unique_sources = []

    seen = set()

    for source in sources:

        # ------------------------------
        # RAG SOURCE
        # ------------------------------

        if "page" in source:

            key = (
                "RAG",
                source.get("title"),
                source.get("page"),
                source.get("chunk")
            )

        # ------------------------------
        # WEB SOURCE
        # ------------------------------

        elif "url" in source:

            key = (
                "WEB",
                source.get("url")
            )

        else:

            key = str(source)

        if key not in seen:

            seen.add(key)

            unique_sources.append(
                source
            )

    # Sort RAG sources by relevance.
    # Smaller distance = more relevant.
    rag_sources = [
        source
        for source in unique_sources
        if "page" in source
    ]

    other_sources = [
        source
        for source in unique_sources
        if "page" not in source
    ]

    rag_sources.sort(
        key=lambda source: source.get(
            "distance",
            float("inf")
        )
    )

    return rag_sources + other_sources


# ==========================================
# CONTEXT BUILDING
# ==========================================

def build_context(
    tool_results
):

    context_parts = []

    for result in tool_results:

        tool = result["tool"]

        data = result["result"]

        if tool == "RAG":

            documents = data.get(
                "documents",
                [[]]
            )[0]

            for document in documents:

                context_parts.append(
                    f"RAG:\n{document}"
                )

        elif tool == "WEB":

            web_results = data.get(
                "results",
                []
            )

            for result in web_results:

                title = result.get(
                    "title",
                    ""
                )

                content = result.get(
                    "content",
                    ""
                )

                url = result.get(
                    "url",
                    ""
                )

                context_parts.append(
                    f"WEB:\n"
                    f"Title: {title}\n"
                    f"Content: {content}\n"
                    f"URL: {url}"
                )

        elif tool == "CALCULATOR":

            context_parts.append(
                f"CALCULATOR:\n{data}"
            )

    return "\n\n".join(
        context_parts
    )


# ==========================================
# MAIN AGENT
# ==========================================

def agent(
    question,
    chat_history=None
):

    if chat_history is None:
        chat_history = []

    activity = []

    original_question = question

    activity.append(
        "Question received"
    )

    # --------------------------------------
    # Conversation contextualization
    # --------------------------------------

    if chat_history:

        try:

            question = contextualize_question(
                question,
                chat_history
            )

            activity.append(
                "Conversation context analyzed"
            )

        except Exception:

            # If contextualization fails,
            # continue with original question.

            question = original_question

            activity.append(
                "Conversation context unavailable; "
                "using original question"
            )

    if question != original_question:

        activity.append(
            f"Question contextualized: {question}"
        )

    state = {

        "question": question,

        "tools_used": [],

        "tool_results": [],

        "sources": []

    }

    max_iterations = 2

    # ======================================
    # AGENT LOOP
    # ======================================

    for iteration in range(
        max_iterations
    ):

        activity.append(
            f"Agent iteration {iteration + 1}"
        )

        tool = choose_tool(
            question,
            state["tools_used"]
        )

        activity.append(
            f"Selected tool: {tool}"
        )

        # ----------------------------------
        # GENERAL
        # ----------------------------------

        if tool == "GENERAL":

            try:

                answer = generate_general_answer(
                    question
                )

                activity.append(
                    "Generated general knowledge answer"
                )

                return (
                    answer,
                    state["tools_used"],
                    clean_sources(
                        state["sources"]
                    ),
                    activity
                )

            except Exception as error:

                activity.append(
                    "General AI response failed"
                )

                return (
                    f"Unable to generate an answer "
                    f"right now. Please try again.\n\n"
                    f"Error: {str(error)}",
                    state["tools_used"],
                    state["sources"],
                    activity
                )

        # ----------------------------------
        # CALCULATOR
        # ----------------------------------

        if tool == "CALCULATOR":

            expression = extract_expression(
                question
            )

            activity.append(
                f"Calculator expression: {expression}"
            )

            result = calculator(
                expression
            )

            state["tools_used"].append(
                "CALCULATOR"
            )

            state["tool_results"].append({

                "tool": "CALCULATOR",

                "result": result

            })

            activity.append(
                "Calculation completed"
            )

            return (
                result,
                state["tools_used"],
                state["sources"],
                activity
            )

        # ----------------------------------
        # RAG / WEB
        # ----------------------------------

        try:

            result = execute_tool(
                tool,
                question
            )

        except Exception as error:

            activity.append(
                f"{tool} tool failed"
            )

            error_message = (
                f"The {tool} tool could not be used "
                f"right now.\n\n"
                f"Error: {str(error)}"
            )

            return (
                error_message,
                state["tools_used"],
                state["sources"],
                activity
            )

        state["tools_used"].append(
            tool
        )

        state["tool_results"].append({

            "tool": tool,

            "result": result

        })

        # ----------------------------------
        # RAG SOURCES
        # ----------------------------------

        if tool == "RAG":

            rag_sources = extract_rag_sources(
                result
            )

            state["sources"].extend(
                rag_sources
            )

            activity.append(
                "Retrieved relevant document passages"
            )

        # ----------------------------------
        # WEB SOURCES
        # ----------------------------------

        elif tool == "WEB":

            web_sources = extract_web_sources(
                result
            )

            state["sources"].extend(
                web_sources
            )

            activity.append(
                "Retrieved current web information"
            )

        # ----------------------------------
        # Decide whether another tool
        # is needed.
        # ----------------------------------

        if (
            iteration + 1
            >= max_iterations
        ):

            break

        if (
            "RAG" in state["tools_used"]
            and "WEB" not in state["tools_used"]
            and detect_web_question(question)
        ):

            activity.append(
                "Additional web information required"
            )

            continue

        break

    # ======================================
    # FINAL SYNTHESIS
    # ======================================

    activity.append(
        "Combining tool results"
    )

    combined_context = build_context(
        state["tool_results"]
    )

    try:

        answer = generate_answer(
            question,
            combined_context
        )

        activity.append(
            "Final answer generated"
        )

    except Exception as error:

        answer = (
            "The AI could not generate the final "
            "response right now.\n\n"
            f"Error: {str(error)}"
        )

        activity.append(
            "Final answer generation failed"
        )

    state["sources"] = clean_sources(
        state["sources"]
    )

    return (
        answer,
        state["tools_used"],
        state["sources"],
        activity
    )