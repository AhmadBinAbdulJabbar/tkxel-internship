# Research Agent Project

## Architecture
- tools.py — all tool functions and their JSON schemas
- agent.py — the ReAct loop, system prompt, conversation memory
- main.py — CLI entry point

## Key patterns
- All tools return strings — never None, never raise
- Use safe_tool_call() for any tool execution
- Conversation memory lives in main.py and is passed to run_agent()

## When adding a new tool
1. Write the function in tools.py
2. Add schema to TOOL_SCHEMAS list
3. Add to AVAILABLE_FUNCTIONS registry