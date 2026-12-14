from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from llm import get_llm
from tools import TOOLS, TOOLS_BY_NAME

SYSTEM_PROMPT = (
    "You are a helpful task assistant. Use the provided tools to add, list, "
    "and delete tasks whenever the user asks to manage their to-do list. "
    "After tool calls complete, give a clear and concise final response."
)


def extract_text(content) -> str:
    """Safely extract plain text from a LangChain message content field."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )
    return str(content)


def run_agent(user_input: str, llm_with_tools, history: list) -> str:
    """Run one turn of the task assistant and return the final response."""
    history.append(HumanMessage(content=user_input))

    while True:
        response = llm_with_tools.invoke(history)
        history.append(response)

        if not response.tool_calls:
            return extract_text(response.content)

        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_fn = TOOLS_BY_NAME.get(tool_name)

            if tool_fn is None:
                result = f"Error: Tool '{tool_name}' not found."
            else:
                result = tool_fn.invoke(tool_args)

            history.append(
                ToolMessage(content=str(result), tool_call_id=tool_call["id"])
            )


def main():
    llm_with_tools = get_llm(tools=TOOLS)
    history = [SystemMessage(content=SYSTEM_PROMPT)]

    print("Task Assistant ready. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            break

        answer = run_agent(user_input, llm_with_tools, history)
        print(f"\nAssistant: {answer}\n")


if __name__ == "__main__":
    main()