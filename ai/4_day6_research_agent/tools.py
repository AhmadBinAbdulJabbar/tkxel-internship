"""
tools.py — All tools the research agent can use.
Each tool has: (1) a Python function, (2) a JSON schema for the LLM.
"""

import os
import json
import requests
from datetime import datetime
from bs4 import BeautifulSoup

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
NOTES_FILE = "notes.json"


# ── Tool 1: Web Search ───────────────────────────────────────────
def web_search(query: str, num_results: int = 3) -> str:
    """Search the web using Tavily API."""
    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key":       TAVILY_API_KEY,
                "query":         query,
                "max_results":   num_results,
                "search_depth":  "basic"
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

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

    except requests.exceptions.Timeout:
        return "Error: Search timed out"
    except requests.exceptions.RequestException as e:
        return f"Error: Search failed — {str(e)}"


# ── Tool 2: Fetch Web Page ───────────────────────────────────────
def fetch_page(url: str) -> str:
    """Download a page and extract its readable text."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Research Agent) Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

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

    except requests.exceptions.Timeout:
        return "Error: Page fetch timed out"
    except requests.exceptions.RequestException as e:
        return f"Error: Could not fetch page — {str(e)}"


# ── Tool 3: Save Note ────────────────────────────────────────────
def save_note(topic: str, content: str) -> str:
    """Save a research note to disk."""
    try:
        # Load existing notes
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, "r") as f:
                notes = json.load(f)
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

        with open(NOTES_FILE, "w") as f:
            json.dump(notes, f, indent=2)

        return f"✓ Note saved under topic '{topic}'"

    except Exception as e:
        return f"Error saving note: {str(e)}"


# ── Tool 4: Read Notes ───────────────────────────────────────────
def read_notes(topic: str = "") -> str:
    """Read previously saved notes. Leave topic empty to list all topics."""
    try:
        if not os.path.exists(NOTES_FILE):
            return "No notes saved yet"

        with open(NOTES_FILE, "r") as f:
            notes = json.load(f)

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
        return f"Error reading notes: {str(e)}"


# ── Tool 5: Calculator ───────────────────────────────────────────
def calculator(expression: str) -> str:
    """Evaluate a math expression safely."""
    try:
        result = eval(expression, {"__builtins__": {}})
        return str(result)
    except Exception as e:
        return f"Calculation error: {str(e)}"


# ── Tool 6: Current Date ─────────────────────────────────────────
def get_current_date() -> str:
    """Return today's date and time."""
    now = datetime.now()
    return now.strftime("%A, %B %d, %Y at %H:%M")


# ── Registry — maps name → function ──────────────────────────────
AVAILABLE_FUNCTIONS = {
    "web_search":       web_search,
    "fetch_page":       fetch_page,
    "save_note":        save_note,
    "read_notes":       read_notes,
    "calculator":       calculator,
    "get_current_date": get_current_date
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
    }
]