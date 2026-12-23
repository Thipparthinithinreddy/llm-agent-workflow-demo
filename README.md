# LLM Agent Workflow Demo

A small agentic workflow built by **Nithin Reddy Thipparthi** — an LLM planner
that breaks a task into tool calls, executes the tools, and returns the result.
This goes beyond standard prompt applications: the model plans, the code acts.

## How it works
1. **Plan** — an LLM API (OpenAI-compatible) receives the task and the tool list,
   and returns a JSON plan of tool calls.
2. **Act** — the agent executes each tool: `calculator` (safe arithmetic) and
   `text_stats` (word/character counts).
3. **Report** — results are returned step by step.

No API key? It still runs: a deterministic offline planner handles common
tasks so anyone can try it immediately.

## Run it
```bash
python -m src.agent "What is 15% of 240?"
# With a real LLM API:
OPENAI_API_KEY=your_key python -m src.agent "Summarize the word count of this sentence"
```

## Tests
```bash
python -m pytest tests/ -q
```

## Stack
Python 3, standard library only (urllib for the LLM API), pytest.
