"""
tools.py — All tools the research agent can use.
Each tool has: (1) a Python function, (2) a JSON schema for the LLM.
"""

import os
import json
import asyncio
import logging
import aiohttp
import aiofiles
from datetime import datetime
from bs4 import BeautifulSoup
from openai import AsyncOpenAI

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
NOTES_FILE = "notes.json"

logger = logging.getLogger("agent.tools")

_openai_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ── Shared HTTP session (lazy init) ─────────────────────────────
_http_session: aiohttp.ClientSession | None = None


async def _get_http_session() -> aiohttp.ClientSession:
    global _http_session
    if _http_session is None or _http_session.closed:
        _http_session = aiohttp.ClientSession()
    return _http_session


async def close_http_session():
    """Close the shared HTTP session. Call on shutdown."""
    global _http_session
    if _http_session and not _http_session.closed:
        await _http_session.close()
        _http_session = None


# ── Lock for notes.json read-modify-write ───────────────────────
_notes_lock = asyncio.Lock()


# ── Tool 1: Web Search ───────────────────────────────────────────
async def web_search(query: str, num_results: int = 3) -> str:
    """Search the web using Tavily API."""
    try:
        logger.info("web_search(query=%r, num_results=%r)", query, num_results)
        session = await _get_http_session()
        async with session.post(
            "https://api.tavily.com/search",
            json={
                "api_key":       TAVILY_API_KEY,
                "query":         query,
                "max_results":   num_results,
                "search_depth":  "basic"
            },
            timeout=aiohttp.ClientTimeout(total=10)
        ) as response:
            response.raise_for_status()
            data = await response.json()

        if not data.get("results"):
            return "No results found"

        formatted = []
        for i, r in enumerate(data["results"], 1):
            formatted.append(
                f"{i}. {r['title']}\n"
                f"   URL: {r['url']}\n"
                f"   {r['content'][:300]}..."
            )
        return "\n\n".join(formatted)

    except asyncio.TimeoutError:
        logger.warning("web_search timed out")
        return "Error: Search timed out"
    except aiohttp.ClientError as e:
        logger.exception("web_search request failed")
        return f"Error: Search failed — {str(e)}"


# ── Tool 2: Fetch Web Page ───────────────────────────────────────
async def fetch_page(url: str) -> str:
    """Download a page and extract its readable text."""
    try:
        logger.info("fetch_page(url=%r)", url)
        headers = {
            "User-Agent": "Mozilla/5.0 (Research Agent) Safari/537.36"
        }
        session = await _get_http_session()
        async with session.get(
            url, headers=headers,
            timeout=aiohttp.ClientTimeout(total=10)
        ) as response:
            response.raise_for_status()
            html = await response.text()

        soup = BeautifulSoup(html, "html.parser")

        # Remove script and style elements
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        # Get text and clean it
        text = soup.get_text(separator="\n", strip=True)
        lines = [line for line in text.split("\n") if line.strip()]
        cleaned = "\n".join(lines)

        # Truncate — LLMs have limits
        max_chars = 4000
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars] + "\n\n[... truncated ...]"

        return cleaned

    except asyncio.TimeoutError:
        logger.warning("fetch_page timed out: %r", url)
        return "Error: Page fetch timed out"
    except aiohttp.ClientError as e:
        logger.exception("fetch_page request failed: %r", url)
        return f"Error: Could not fetch page — {str(e)}"


# ── Tool 3: Save Note ────────────────────────────────────────────
async def save_note(topic: str, content: str) -> str:
    """Save a research note to disk."""
    try:
        logger.info("save_note(topic=%r, content_len=%s)", topic, len(content) if content is not None else 0)
        async with _notes_lock:
            # Load existing notes
            if os.path.exists(NOTES_FILE):
                async with aiofiles.open(NOTES_FILE, "r") as f:
                    raw = await f.read()
                    notes = json.loads(raw)
            else:
                notes = {}

            timestamp = datetime.now().isoformat()

            # Append under this topic
            if topic not in notes:
                notes[topic] = []

            notes[topic].append({
                "timestamp": timestamp,
                "content":   content
            })

            async with aiofiles.open(NOTES_FILE, "w") as f:
                await f.write(json.dumps(notes, indent=2))

        return f"✓ Note saved under topic '{topic}'"

    except Exception as e:
        logger.exception("save_note failed")
        return f"Error saving note: {str(e)}"


# ── Tool 4: Read Notes ───────────────────────────────────────────
async def read_notes(topic: str = "") -> str:
    """Read previously saved notes. Leave topic empty to list all topics."""
    try:
        logger.info("read_notes(topic=%r)", topic)
        if not os.path.exists(NOTES_FILE):
            return "No notes saved yet"

        async with aiofiles.open(NOTES_FILE, "r") as f:
            raw = await f.read()
            notes = json.loads(raw)

        if not notes:
            return "No notes saved yet"

        # List all topics if no topic specified
        if not topic:
            topics = list(notes.keys())
            return f"Available topics: {', '.join(topics)}"

        # Return notes for specific topic
        if topic not in notes:
            return f"No notes found for topic '{topic}'. " \
                   f"Available: {', '.join(notes.keys())}"

        entries = notes[topic]
        formatted = []
        for entry in entries:
            formatted.append(f"[{entry['timestamp']}]\n{entry['content']}")

        return "\n\n".join(formatted)

    except Exception as e:
        logger.exception("read_notes failed")
        return f"Error reading notes: {str(e)}"


# ── Tool 5: Calculator ───────────────────────────────────────────
def calculator(expression: str) -> str:
    """Evaluate a math expression safely."""
    try:
        logger.info("calculator(expression=%r)", expression)
        result = eval(expression, {"__builtins__": {}})
        return str(result)
    except Exception as e:
        logger.exception("calculator failed")
        return f"Calculation error: {str(e)}"


# ── Tool 6: Current Date ─────────────────────────────────────────
def get_current_date() -> str:
    """Return today's date and time."""
    logger.info("get_current_date()")
    now = datetime.now()
    return now.strftime("%A, %B %d, %Y at %H:%M")


# ── Tool 7: Summarize Notes ──────────────────────────────────────
async def summarize_notes(topic: str) -> str:
    """
    Summarize all saved notes under a topic using the OpenAI API.
    """
    try:
        logger.info("summarize_notes(topic=%r)", topic)
        if not os.path.exists(NOTES_FILE):
            return "No notes saved yet"

        async with aiofiles.open(NOTES_FILE, "r") as f:
            raw = await f.read()
            notes = json.loads(raw)

        if not notes:
            return "No notes saved yet"

        if topic not in notes:
            return f"No notes found for topic '{topic}'. Available: {', '.join(notes.keys())}"

        entries = notes[topic]
        if not entries:
            return f"No notes found for topic '{topic}'."

        # Build a compact input for summarization (avoid runaway token usage).
        joined = []
        for entry in entries:
            ts = entry.get("timestamp", "")
            content = entry.get("content", "")
            joined.append(f"[{ts}]\n{content}")
        raw_notes = "\n\n".join(joined)

        max_chars = 12000
        if len(raw_notes) > max_chars:
            raw_notes = raw_notes[:max_chars] + "\n\n[... truncated ...]"

        resp = await _openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You summarize research notes for a software/research assistant. "
                        "Be concise but capture key takeaways, decisions, open questions, and sources (URLs) if present."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Summarize my notes for topic '{topic}':\n\n{raw_notes}",
                },
            ],
        )
        summary = resp.choices[0].message.content or ""
        logger.info("summarize_notes produced %s chars", len(summary))
        return summary.strip() or "Summary was empty."

    except Exception as e:
        logger.exception("summarize_notes failed")
        return f"Error summarizing notes: {str(e)}"


# ── Registry — maps name → function ──────────────────────────────
AVAILABLE_FUNCTIONS = {
    "web_search":       web_search,
    "fetch_page":       fetch_page,
    "save_note":        save_note,
    "read_notes":       read_notes,
    "calculator":       calculator,
    "get_current_date": get_current_date,
    "summarize_notes":  summarize_notes,
}

# ── Schemas — the LLM reads these to decide when to call tools ───
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name":        "web_search",
            "description": "Search the web for current information. "
                           "Use for any factual question requiring up-to-date data.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type":        "string",
                        "description": "Search query — keep short and specific"
                    },
                    "num_results": {
                        "type":        "integer",
                        "description": "Number of results (default 3)"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name":        "fetch_page",
            "description": "Download and read a web page's content. "
                           "Use after web_search to read a promising result in full.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type":        "string",
                        "description": "Full URL including https://"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name":        "save_note",
            "description": "Save a research note for later reference. "
                           "Use when you find important information worth keeping.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type":        "string",
                        "description": "Short topic name e.g. 'llm_research'"
                    },
                    "content": {
                        "type":        "string",
                        "description": "The note content"
                    }
                },
                "required": ["topic", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name":        "read_notes",
            "description": "Read previously saved notes. "
                           "Leave topic empty to see all available topics.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type":        "string",
                        "description": "Topic to read, or empty to list topics"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name":        "calculator",
            "description": "Evaluate math expressions. "
                           "Use for any calculation — never do math mentally.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type":        "string",
                        "description": "Math expression e.g. '2026 - 1991'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name":        "get_current_date",
            "description": "Get today's date and time. Use when the user asks "
                           "about 'today', 'now', or time-sensitive information.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name":        "summarize_notes",
            "description": "Summarize all saved notes under a topic. "
                           "Use when there are many notes and you need a concise recap before answering.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Topic name to summarize"
                    }
                },
                "required": ["topic"]
            }
        }
    }
]
