# Research Agent Project

## What this project does
A ReAct-pattern research agent built with OpenAI function calling.
The agent can search the web (Tavily), fetch pages, save/read notes, 
do math, and check the date.

## File structure
- `tools.py` — Tool functions + JSON schemas
- `agent.py` — ReAct loop, system prompt, conversation memory
- `main.py` — CLI entry point with session state
- `notes.json` — Agent's persistent note storage (gitignored)

## Conventions
- All tools return strings — never None, never raise
- Use `safe_tool_call()` for any tool execution
- Tool schemas and registry must stay in sync
- When adding a new tool: function → schema → registry → system prompt

## Running
```bash
source venv/bin/activate
python main.py
```

## Known issues / TODO
- No context summarization for long conversations yet
- Tool errors are passed back to model but not logged to file
