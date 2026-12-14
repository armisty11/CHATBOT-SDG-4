
"""Run a bounded decide → tool → decide loop."""

import json
import logging
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import ValidationError

from agent.controller import choose
from tools.registry import TOOLS

MAX_DECISIONS = 4
logger = logging.getLogger(__name__)


class State(TypedDict):
    query: str
    history: list[dict]
    observations: list[dict]
    decision: dict
    steps: int
    answer: str


def decide(state):
    if state["steps"] >= MAX_DECISIONS:
        return {
            "answer": (
                "I could not complete the request using the available "
                "information. Please try a more specific question."
            )
        }

    try:
        decision = choose(state)

    except Exception as error:
        logger.warning(
            "Model request failed (%s)",
            type(error).__name__
        )
        return {
            "answer": (
                "The model could not respond. "
                "Please try again shortly."
            )
        }

    return {
        "decision": decision,
        "answer": decision.get("answer", ""),
        "steps": state["steps"] + 1
    }


def execute_tool(state):
    decision = state["decision"]
    name = decision.get("tool")
    tool = TOOLS.get(name)

    if tool is None:
        result = {
            "status": "error",
            "detail": "Requested tool is unavailable."
        }

    else:
        try:
            args = tool.inputs.model_validate(
                decision.get("args", {})
            )

            result = tool.run(**args.model_dump())

            if len(json.dumps(result, ensure_ascii=False)) > 8000:
                result = {"status": "error", "detail": "The tool result is too large. Narrow the request."}

        except ValidationError:
            result = {
                "status": "error",
                "detail": "Tool inputs are missing or invalid."
            }

        except Exception as error:
            logger.warning(
                "Tool %s failed (%s)",
                name,
                type(error).__name__
            )
            result = {
                "status": "error",
                "detail": "The tool failed."
            }

    observation = {
        "tool": name,
        "result": result
    }

    return {
        "observations": state["observations"] + [observation]
    }


def next_step(state):
    if state["answer"]:
        return "finish"

    if state["steps"] >= MAX_DECISIONS:
        return "finish"

    return "tool"


builder = StateGraph(State)

builder.add_node("decide", decide)
builder.add_node("tool", execute_tool)

builder.add_edge(START, "decide")

builder.add_conditional_edges(
    "decide",
    next_step,
    {
        "finish": END,
        "tool": "tool"
    }
)

builder.add_edge("tool", "decide")

graph = builder.compile()


def reply(query, history):
    result = graph.invoke({
        "query": query,
        "history": history,
        "observations": [],
        "decision": {},
        "steps": 0,
        "answer": ""
    })

    return {
        "answer": result["answer"][:6000],
        "tools": [
            item["tool"]
            for item in result["observations"]
        ]
    }