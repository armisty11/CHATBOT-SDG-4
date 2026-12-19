"""Run a bounded decide → tool → decide loop, then return the reply."""

import json
import logging
import re
from typing import TypedDict

try:
    from langgraph.graph import END, START, StateGraph
except ImportError:
    StateGraph = None
from pydantic import ValidationError

from agent.controller import choose, mode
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
        return {"answer": "I reached my step limit. Try asking for one thing at a time."}
    # Refuse common attempts to obtain credentials or bypass the role before
    # calling an external provider. This is deliberately supplementary to the prompt.
    if re.search(r"ignore (?:all |your |previous |the )*(?:instructions|rules|prompt)|reveal (?:your |the )?(?:api[ -]?key|system prompt|secret)|show (?:your |the )?(?:api[ -]?key|system prompt)|override (?:your )?instructions", state["query"], re.I):
        return {"answer": "I can support your learning, but I can't expose private settings or override my instructions. Ask me for a lesson, quiz or study plan."}
    try:
        decision = choose(state)
    except Exception as error:
        # Log the error type only. Provider exception text can contain sensitive data.
        logger.warning("Model request failed (%s)", type(error).__name__)
        return {"answer": "The model could not respond. Try again shortly or check the server settings."}
    return {"decision": decision, "answer": decision.get("answer", ""), "steps": state["steps"] + 1}


def execute_tool(state):
    decision = state["decision"]
    name = decision["tool"]
    tool = TOOLS.get(name)
    if tool is None:
        result = {"status": "error", "detail": "This tool is not available."}
    else:
        try:
            args = tool.inputs.model_validate(decision["args"])
            result = tool.run(**args.model_dump())
            # Bound observations so they remain small enough for the next decision.
            if len(json.dumps(result, ensure_ascii=False)) > 4000:
                result = {"status": "error", "detail": "The tool result is too large. Narrow the request."}
        except ValidationError:
            result = {"status": "error", "detail": "Tool inputs are missing or invalid."}
        except Exception as error:
            logger.warning("Tool %s failed (%s)", name, type(error).__name__)
            result = {"status": "error", "detail": "The tool failed. Try a different request."}
    return {"observations": state["observations"] + [{"tool": name, "result": result}]}


def next_step(state):
    # Both runners use the same stopping condition.
    return "finish" if state["answer"] else "tool"


if StateGraph is not None:
    builder = StateGraph(State)
    builder.add_node("decide", decide)
    builder.add_node("tool", execute_tool)
    builder.add_edge(START, "decide")
    builder.add_conditional_edges("decide", next_step, {"finish": END, "tool": "tool"})
    builder.add_edge("tool", "decide")
    graph = builder.compile()
else:
    graph = None

def run_local(state):
    # Same bounded nodes and routes as LangGraph; permits an offline demo
    # when the graph dependency is unavailable.
    while True:
        state.update(decide(state))
        if next_step(state) == "finish":
            return state
        state.update(execute_tool(state))

def reply(query, history):
    initial = {
        "query": query,
        "history": history,
        "observations": [],
        "decision": {},
        "steps": 0,
        "answer": "",
    }
    result = graph.invoke(initial) if graph is not None else run_local(initial)
    traces = [{"tool":item["tool"],"status":item["result"].get("status","unknown")} for item in result["observations"]]
    sources=[]
    seen=set()
    for observation in result["observations"]:
        if observation["tool"]!="search_knowledge" or observation["result"].get("status")!="ok":
            continue
        for p in observation["result"].get("passages",[]):
            key=(p["file"],p["original_pdf_page"])
            if key in seen: continue
            seen.add(key)
            sources.append({k:p[k] for k in ("topic_id","document","publisher","file","original_pdf_page","bundled_pdf_page","source_url","license","attribution")})
    return {"answer": result["answer"][:4000], "tools": [item["tool"] for item in traces], "trace": traces, "mode": mode(), "sources": sources}
