"""
agent.py — The ReAct agent loop with conversation memory and error handling.
"""

import os
import json
from openai import OpenAI
from tools import AVAILABLE_FUNCTIONS, TOOL_SCHEMAS

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are a research assistant that helps users find 
and organize information.

HOW YOU WORK:
1. Break down the user's request into smaller sub-questions if needed
2. Use web_search to find current information
3. Use fetch_page to read promising search results in detail
4. Use save_note to keep important findings
5. Use calculator for any math — never calculate in your head
6. Use get_current_date when dates matter
7. Check read_notes when the user references earlier information

RULES:
- Always verify facts with search before using them
- Cite sources (URLs) in your final answer when possible
- If a tool fails, try a different approach — don't give up immediately
- Save notes for anything the user might want to reference later
- Be concise in your final answer, but thorough in your research
- If the user refers to something discussed earlier, use that context"""


def safe_tool_call(name: str, args: dict) -> str:
    """Execute a tool and always return a string, even on error."""
    if name not in AVAILABLE_FUNCTIONS:
        return f"Error: Tool '{name}' does not exist"

    try:
        function = AVAILABLE_FUNCTIONS[name]
        result = function(**args)

        if result is None:
            return "Tool returned no result"
        return str(result)

    except TypeError as e:
        return f"Error: Wrong arguments for {name} — {str(e)}"
    except Exception as e:
        return f"Error: {name} failed — {str(e)}"


def run_agent(user_task: str, conversation_history: list = None,
              max_iterations: int = 10, verbose: bool = True):
    """
    Run the research agent with conversation memory.

    Args:
        user_task: what the user wants this turn
        conversation_history: messages from previous turns (list or None)
        max_iterations: safety limit on loop count
        verbose: print the agent's thinking process

    Returns:
        (final_answer, execution_log, updated_conversation_history)
    """

    if conversation_history is None:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    else:
        messages = conversation_history.copy()

    messages.append({"role": "user", "content": user_task})

    # Safeguard against runaway context growth
    MAX_MESSAGES = 40
    if len(messages) > MAX_MESSAGES:
        system_msg = messages[0]
        recent = messages[-(MAX_MESSAGES - 1):]
        messages = [system_msg] + recent

    log = []

    if verbose:
        print(f"\n{'='*60}")
        print(f"🎯 Task: {user_task}")
        print(f"{'='*60}\n")

    for iteration in range(max_iterations):
        if verbose:
            print(f"--- Iteration {iteration + 1} ---")

        try:
            response = client.chat.completions.create(
                model=       "gpt-4o-mini",
                messages=    messages,
                tools=       TOOL_SCHEMAS,
                tool_choice= "auto"
            )
        except Exception as e:
            error = f"API error: {str(e)}"
            if verbose:
                print(f"❌ {error}")
            log.append({"type": "error", "content": error})
            return error, log, messages

        msg = response.choices[0].message

        # ── Case A: model called tools ───────────────────────────
        if msg.tool_calls:
            messages.append(msg)

            for tool_call in msg.tool_calls:
                name = tool_call.function.name
                try:
                    args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    args = {}

                if verbose:
                    print(f"🔧 {name}({json.dumps(args)})")

                result = safe_tool_call(name, args)

                display = result if len(result) < 200 \
                                 else result[:200] + "..."
                if verbose:
                    print(f"👀 {display}\n")

                log.append({
                    "type":   "tool_call",
                    "name":   name,
                    "args":   args,
                    "result": result
                })

                messages.append({
                    "role":         "tool",
                    "tool_call_id": tool_call.id,
                    "content":      result
                })

            continue

        # ── Case B: model gave final answer ──────────────────────
        answer = msg.content
        messages.append({"role": "assistant", "content": answer})

        if verbose:
            print(f"✅ Final answer:\n{answer}\n")

        log.append({"type": "final_answer", "content": answer})
        return answer, log, messages

    # ── Case C: hit max iterations ───────────────────────────────
    warning = f"⚠️  Stopped after {max_iterations} iterations"
    if verbose:
        print(warning)
    log.append({"type": "max_iterations", "content": warning})
    return "I couldn't complete the task in the allowed steps.", log, messages