import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


def get_llm(tools: list | None = None):
    """Initialize the Gemini LLM and optionally bind LangChain tools."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        temperature=None,
        google_api_key=api_key,
    )

    if tools:
        return llm.bind_tools(tools)
    return llm