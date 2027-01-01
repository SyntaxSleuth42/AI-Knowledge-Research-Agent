import os
import requests

from dotenv import load_dotenv


load_dotenv()


API_URL = (
    "https://openrouter.ai/api/v1/chat/completions"
)

MODEL = "openrouter/free"


def call_openrouter(prompt):

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:

        raise RuntimeError(
            "OPENROUTER_API_KEY is not configured. "
            "Add it to the environment or Streamlit secrets."
        )

    try:

        response = requests.post(

            API_URL,

            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },

            json={

                "model": MODEL,

                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                "temperature": 0

            },

            timeout=60

        )

        if response.status_code == 429:

            raise RuntimeError(
                "OpenRouter rate limit reached. "
                "Please wait and try again."
            )

        response.raise_for_status()

        data = response.json()

        return (
            data["choices"][0]["message"]["content"]
            .strip()
        )

    except requests.exceptions.Timeout:

        raise RuntimeError(
            "OpenRouter request timed out."
        )

    except requests.exceptions.RequestException as error:

        raise RuntimeError(
            f"OpenRouter request failed: {str(error)}"
        )

    except (KeyError, IndexError):

        raise RuntimeError(
            "Unexpected response received from OpenRouter."
        )


# ==========================================
# CONTEXTUALIZE QUESTION
# ==========================================

def contextualize_question(
    question,
    chat_history
):

    if not chat_history:

        return question

    conversation = ""

    for chat in chat_history[-5:]:

        conversation += (
            f"User: {chat['question']}\n"
            f"AI: {chat['answer']}\n\n"
        )

    prompt = f"""
You are a question contextualizer.

Rewrite the user's latest question so that it can be
understood without needing the previous conversation.

Use the conversation history only when necessary.

If the question is already clear and independent,
return it unchanged.

Do not answer the question.

Return ONLY the rewritten question.

Conversation history:
{conversation}

Latest question:
{question}

Rewritten question:
"""

    return call_openrouter(
        prompt
    )


# ==========================================
# RAG / TOOL ANSWER
# ==========================================

def generate_answer(
    question,
    context
):

    prompt = f"""
You are an AI research assistant.

Answer the user's question using the provided tool results.

The context may contain results from multiple tools:

- RAG: Information retrieved from the user's uploaded documents.
- WEB: Information retrieved from web search.
- CALCULATOR: Results from mathematical calculations.

Important rules:

1. Use RAG information when answering questions about
   the user's uploaded documents.

2. Use WEB information when answering questions about
   current, recent, latest, or internet-based information.

3. If both RAG and WEB information are provided,
   combine them appropriately.

4. Do not claim that information came from the user's PDF
   unless it is inside the RAG context.

5. Do not invent information that is not supported
   by the provided context.

6. Clearly distinguish document-based information from
   current web information when useful.

7. If the provided context does not contain enough
   information to answer the question, say so.

Context:
{context}

Question:
{question}

Answer:
"""

    return call_openrouter(
        prompt
    )


# ==========================================
# GENERAL KNOWLEDGE ANSWER
# ==========================================

def generate_general_answer(
    question
):

    prompt = f"""
You are a helpful AI assistant.

Answer the following question clearly and accurately.

Question:
{question}

Answer:
"""

    return call_openrouter(
        prompt
    )
