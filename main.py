"""Ask the refund agent one question from the command line.

    python main.py "I am user123, I would like a refund for the book"
"""

import sys

from agent.agent import agent


def ask(question):
    """Run the agent once; return its final answer and the tools it called, in order."""
    response = agent.invoke({"messages": [{"role": "user", "content": question}]})
    structured = response.get("structured_response")
    answer = structured.answer if structured is not None else response["messages"][-1].content
    tools_called = []
    for message in response["messages"]:
        tools_called.extend(call["name"] for call in getattr(message, "tool_calls", None) or [])
    return answer, tools_called


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "I am user123, I would like a refund for the book and the pen"
    answer, tools_called = ask(question)
    print("tools:", " -> ".join(tools_called) or "(none)")
    print("answer:", answer)
