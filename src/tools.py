import os

from tavily import TavilyClient
from dotenv import load_dotenv


load_dotenv()


# ==========================================
# CALCULATOR
# ==========================================

def calculator(expression):

    try:

        allowed_characters = (
            "0123456789+-*/().% "
        )

        expression = "".join(
            char
            for char in expression
            if char in allowed_characters
        )

        if not expression.strip():

            return (
                "Unable to calculate: "
                "no valid mathematical expression found."
            )

        result = eval(
            expression,
            {"__builtins__": None},
            {}
        )

        return str(result)

    except ZeroDivisionError:

        return (
            "Unable to calculate: "
            "division by zero."
        )

    except Exception:

        return (
            "Unable to calculate the expression."
        )


# ==========================================
# WEB SEARCH
# ==========================================

def web_search(query):

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:

        raise RuntimeError(
            "TAVILY_API_KEY is not configured. "
            "Add it to the environment or Streamlit secrets."
        )

    try:

        tavily = TavilyClient(
            api_key=api_key
        )

        response = tavily.search(
            query=query,
            max_results=5
        )

        return response

    except Exception as error:

        raise RuntimeError(
            f"Web search failed: {str(error)}"
        )
