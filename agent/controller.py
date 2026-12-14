
"""Ask Gemini to answer or select the next tool."""

import json
import os
from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

from agent.prompt import SYSTEM_PROMPT
from tools.registry import TOOLS


@lru_cache(maxsize=2)
def model(use_tools=True):
    key = os.getenv("GEMINI_API_KEY", "").strip()

    if not key:
        raise ValueError("Set GEMINI_API_KEY in .env.")

    llm = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"),
        api_key=key,
        max_retries=0,
        timeout=25,
        max_output_tokens=1200,
        temperature=0
    )

    if use_tools and TOOLS:
        return llm.bind_tools([
            tool.declaration(name)
            for name, tool in TOOLS.items()
        ])

    return llm


def choose(state):
    if not SYSTEM_PROMPT.strip():
        return {
            "answer": "Project instructions are missing."
        }

    observations = state.get("observations", [])

    # If a tool has already returned information,
    # ask Gemini to answer using that evidence.
    if observations:
        evidence = json.dumps(
            observations,
            ensure_ascii=False,
            indent=2
        )

        response = model(use_tools=False).invoke([
            (
                "system",
                SYSTEM_PROMPT
                + """

IMPORTANT FINAL ANSWER RULES:
- A tool has already been executed.
- Answer the student's original question using its returned result.
- Do not ask the student to repeat or clarify information
  that is already present in the original question.
- Do not call another tool in this step.
- Do not invent facts that are absent from the tool result.
- If the result does not contain the answer, explain what
  information is missing.
- Include the source filename and page number when available.
"""
            ),
            (
                "human",
                json.dumps({
                    "original_question": state["query"],
                    "conversation_history": state.get("history", []),
                    "retrieved_tool_results": observations
                }, ensure_ascii=False)
            )
        ])

        content = response.content

        if isinstance(content, list):
            content = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            )

        return {
            "answer": str(content or "").strip()
            or "The retrieved information was insufficient."
        }

    # Otherwise, let Gemini decide whether a tool is needed.
    data = {
        "query": state["query"],
        "history": state.get("history", []),
        "observations": []
    }

    response = model(use_tools=True).invoke([
        ("system", SYSTEM_PROMPT),
        ("human", json.dumps(data, ensure_ascii=False))
    ])

    if response.tool_calls:
        call = response.tool_calls[0]

        return {
            "tool": call["name"],
            "args": call["args"]
        }

    if getattr(response, "invalid_tool_calls", None):
        return {
            "answer": "I couldn't process that request. Please try again."
        }

    content = response.content

    if isinstance(content, list):
        content = "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
            and isinstance(block.get("text"), str)
        )

    return {
        "answer": str(content or "").strip()
        or "Could you clarify what you need?"
    }
