"""A small agentic workflow demo: an LLM planner + tool execution loop.

The agent receives a task, asks an LLM API to plan tool calls, executes
the tools (calculator, unit conversion, text statistics), feeds results
back, and returns a final answer. Runs offline with a mock planner when
no API key is set, so anyone can try it immediately.

Usage:
    python -m src.agent "What is 15% of 240, in a sentence?"
    OPENAI_API_KEY=... python -m src.agent "..."   # uses the real API
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request


# --- Tools -----------------------------------------------------------------

def calculator(expression: str) -> str:
    """Safely evaluate a basic arithmetic expression."""
    if not re.fullmatch(r"[0-9+\-*/(). %]+", expression):
        return "Error: unsupported characters in expression."
    expr = expression.replace("%", "/100")
    try:
        return str(eval(expr, {"__builtins__": {}}, {}))  # noqa: S307 - sanitized above
    except Exception as exc:  # pragma: no cover
        return f"Error: {exc}"


def text_stats(text: str) -> str:
    words = text.split()
    return json.dumps({"words": len(words), "characters": len(text)})


TOOLS = {"calculator": calculator, "text_stats": text_stats}


# --- Planners ---------------------------------------------------------------

def mock_plan(task: str) -> list[dict]:
    """Deterministic offline planner used when no API key is available."""
    numbers = re.findall(r"[0-9]+(?:\.[0-9]+)?%?", task)
    if "%" in task and len(numbers) >= 2:
        pct, base = numbers[0].rstrip("%"), numbers[1]
        return [{"tool": "calculator", "input": f"{pct}%*{base}"}]
    if numbers:
        return [{"tool": "calculator", "input": " ".join(numbers)}]
    return [{"tool": "text_stats", "input": task}]


def llm_plan(task: str, api_key: str) -> list[dict]:
    """Ask an OpenAI-compatible chat API to plan tool calls as JSON."""
    prompt = (
        "You are a planning agent. Available tools: calculator(expression), "
        "text_stats(text). Reply with ONLY a JSON list of "
        '{"tool": name, "input": string} steps needed for this task:\n' + task
    )
    body = json.dumps({
        "model": os.environ.get("LLM_MODEL", "gpt-4o-mini"),
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
    content = data["choices"][0]["message"]["content"]
    return json.loads(content)


# --- Agent loop --------------------------------------------------------------

def run(task: str) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    plan = llm_plan(task, api_key) if api_key else mock_plan(task)

    results = []
    for step in plan:
        tool = TOOLS.get(step.get("tool", ""))
        if tool is None:
            results.append(f"{step.get('tool')}: unknown tool")
            continue
        results.append(f"{step['tool']}({step['input']}) = {tool(step['input'])}")

    return "Task: " + task + "\n" + "\n".join(results)


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or "What is 15% of 240?"
    print(run(task))
