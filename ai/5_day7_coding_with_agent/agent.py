"""
agent.py — The ReAct agent loop with conversation memory and error handling.
"""

import argparse
import asyncio
import inspect
import os
import json
import logging
import sys
import time
from openai import AsyncOpenAI
from tools import AVAILABLE_FUNCTIONS, TOOL_SCHEMAS

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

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
8. Use summarize_notes to recap a topic when there are many notes or the user asks for a summary

RULES:
- Always verify facts with search before using them
- Cite sources (URLs) in your final answer when possible
- If a tool fails, try a different approach — don't give up immediately
- Save notes for anything the user might want to reference later
- Be concise in your final answer, but thorough in your research
- If the user refers to something discussed earlier, use that context"""


def setup_logging(verbose: bool) -> logging.Logger:
    """
    Configure logging for the agent.

    - Always logs to `agent.log`
    - If verbose=True, also logs INFO+ to stdout
    - If verbose=False, logs WARNING+ to stdout
    """
    logger = logging.getLogger("agent")
    logger.setLevel(logging.INFO)

    # Avoid duplicating handlers if run_agent() is called multiple times.
    if logger.handlers:
        for h in logger.handlers:
            if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler):
                h.setLevel(logging.INFO if verbose else logging.WARNING)
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler("agent.log", encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setLevel(logging.INFO if verbose else logging.WARNING)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    logger.propagate = False
    return logger


async def safe_tool_call(name: str, args: dict) -> str:
    """
    Execute a tool and always return a string, even on error.
    Handles both sync and async tool functions.
    Logs the tool name, args, result preview, and elapsed time.
    """
    logger = logging.getLogger("agent.safe_tool_call")

    if name not in AVAILABLE_FUNCTIONS:
        logger.warning("Tool '%s' does not exist. Args: %r", name, args)
        return f"Error: Tool '{name}' does not exist"

    function = AVAILABLE_FUNCTIONS[name]
    start_time = time.perf_counter()
    try:
        if inspect.iscoroutinefunction(function):
            result = await function(**args)
        else:
            result = function(**args)
        elapsed = time.perf_counter() - start_time
        preview = (str(result)[:200] + "…") if result and len(str(result)) > 200 else str(result)
        logger.info(
            "Tool: '%s' | Args: %r | Result: %r | Time: %.3fs",
            name, args, preview, elapsed
        )
        if result is None:
            return "Tool returned no result"
        return str(result)
    except TypeError as e:
        elapsed = time.perf_counter() - start_time
        logger.error("TypeError in '%s' with args %r — %s (%.3fs)", name, args, str(e), elapsed)
        return f"Error: Wrong arguments for {name} — {str(e)}"
    except Exception as e:
        elapsed = time.perf_counter() - start_time
        logger.error("Exception in '%s' with args %r — %s (%.3fs)", name, args, str(e), elapsed)
        return f"Error: {name} failed — {str(e)}"


async def run_agent(user_task: str, conversation_history: list = None,
                    max_iterations: int = 10, verbose: bool = True,
                    dry_run: bool = False):
    """
    Run the research agent with conversation memory.

    Args:
        user_task: what the user wants this turn
        conversation_history: messages from previous turns (list or None)
        max_iterations: safety limit on loop count
        verbose: print the agent's thinking process
        dry_run: if True, show tool calls but do not execute them

    Returns:
        (final_answer, execution_log, updated_conversation_history)
    """
    logger = setup_logging(verbose=verbose)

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

    logger.info("Task: %s", user_task)

    for iteration in range(max_iterations):
        logger.info("Iteration %s/%s", iteration + 1, max_iterations)

        try:
            response = await client.chat.completions.create(
                model=       "gpt-4o-mini",
                messages=    messages,
                tools=       TOOL_SCHEMAS,
                tool_choice= "auto"
            )
        except Exception as e:
            error = f"API error: {str(e)}"
            logger.exception("API error")
            log.append({"type": "error", "content": error})
            return error, log, messages

        msg = response.choices[0].message

        # ── Case A: model called tools ───────────────────────────
        if msg.tool_calls:
            messages.append(msg)

            # Parse all tool calls first
            parsed_calls = []
            for tool_call in msg.tool_calls:
                name = tool_call.function.name
                try:
                    args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    args = {}
                parsed_calls.append((tool_call, name, args))
                logger.info("Tool call: %s(%s)", name, json.dumps(args, ensure_ascii=False))

            if dry_run:
                for tool_call, name, args in parsed_calls:
                    result = "[dry-run: tool not executed]"
                    print(f"  [DRY RUN] Would call: {name}({json.dumps(args, ensure_ascii=False)})")
                    logger.info("Dry-run: skipped execution of %s", name)
                    log.append({
                        "type":    "tool_call",
                        "name":    name,
                        "args":    args,
                        "result":  result,
                        "dry_run": True,
                    })
                    messages.append({
                        "role":         "tool",
                        "tool_call_id": tool_call.id,
                        "content":      result
                    })
            else:
                # Execute all tool calls concurrently
                results = await asyncio.gather(
                    *(safe_tool_call(name, args) for _, name, args in parsed_calls)
                )

                # Append results in order (must match tool_call ordering)
                for (tool_call, name, args), result in zip(parsed_calls, results):
                    logger.info("Tool result: %s -> %s", name, result)
                    log.append({
                        "type":    "tool_call",
                        "name":    name,
                        "args":    args,
                        "result":  result,
                        "dry_run": False,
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

        logger.info("Final answer produced (%s chars)", 0 if answer is None else len(answer))
        if verbose and answer:
            # Keep console output simple; full details are in agent.log
            print(answer)

        log.append({"type": "final_answer", "content": answer})
        return answer, log, messages

    # ── Case C: hit max iterations ───────────────────────────────
    warning = f"⚠️  Stopped after {max_iterations} iterations"
    logger.warning(warning)
    log.append({"type": "max_iterations", "content": warning})
    return "I couldn't complete the task in the allowed steps.", log, messages


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the research agent.")
    parser.add_argument("task", help="User task/prompt for the agent to complete")
    parser.add_argument("--max-iterations", type=int, default=10, help="Safety limit on loop count")
    parser.add_argument("--verbose", action="store_true", help="Print agent progress to console")
    return parser.parse_args(argv)


async def _async_main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    answer, _, _ = await run_agent(
        user_task=args.task,
        conversation_history=None,
        max_iterations=args.max_iterations,
        verbose=args.verbose,
    )
    if not args.verbose:
        print(answer)
    return 0


def main(argv: list[str] | None = None) -> int:
    return asyncio.run(_async_main(argv))


if __name__ == "__main__":
    raise SystemExit(main())
