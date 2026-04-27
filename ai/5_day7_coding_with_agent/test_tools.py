"""
test_tools.py — Tests for save_note and read_notes tools.
"""

import json
import pytest
import pytest_asyncio
import tools


# ── Fixture: redirect NOTES_FILE to a temp path ─────────────────

@pytest.fixture(autouse=True)
def isolated_notes(tmp_path, monkeypatch):
    """Point NOTES_FILE at a temp file so tests don't touch real notes.json."""
    notes_path = str(tmp_path / "notes.json")
    monkeypatch.setattr(tools, "NOTES_FILE", notes_path)
    yield notes_path


# ── save_note tests ──────────────────────────────────────────────

@pytest.mark.asyncio
async def test_save_note_happy_path(isolated_notes):
    result = await tools.save_note("research", "LLMs are transformer-based models.")
    assert "research" in result
    assert "saved" in result.lower()

    with open(isolated_notes) as f:
        data = json.load(f)

    assert "research" in data
    assert len(data["research"]) == 1
    assert data["research"][0]["content"] == "LLMs are transformer-based models."
    assert "timestamp" in data["research"][0]


@pytest.mark.asyncio
async def test_save_note_appends_multiple_entries(isolated_notes):
    await tools.save_note("research", "First note.")
    await tools.save_note("research", "Second note.")

    with open(isolated_notes) as f:
        data = json.load(f)

    assert len(data["research"]) == 2
    assert data["research"][0]["content"] == "First note."
    assert data["research"][1]["content"] == "Second note."


@pytest.mark.asyncio
async def test_save_note_multiple_topics(isolated_notes):
    await tools.save_note("topic_a", "Note A.")
    await tools.save_note("topic_b", "Note B.")

    with open(isolated_notes) as f:
        data = json.load(f)

    assert "topic_a" in data
    assert "topic_b" in data


# ── read_notes tests ─────────────────────────────────────────────

@pytest.mark.asyncio
async def test_read_notes_missing_file():
    """No notes.json yet — should say so rather than raise."""
    result = await tools.read_notes()
    assert "no notes" in result.lower()


@pytest.mark.asyncio
async def test_read_notes_empty_topic_lists_topics(isolated_notes):
    """Empty topic argument → list available topics."""
    await tools.save_note("climate", "Rising sea levels.")
    await tools.save_note("ai", "Transformers dominate NLP.")

    result = await tools.read_notes()

    assert "climate" in result
    assert "ai" in result


@pytest.mark.asyncio
async def test_read_notes_happy_path(isolated_notes):
    """Named topic → returns note content."""
    await tools.save_note("physics", "Speed of light is 3e8 m/s.")

    result = await tools.read_notes("physics")

    assert "Speed of light" in result


@pytest.mark.asyncio
async def test_read_notes_unknown_topic(isolated_notes):
    """Requesting a non-existent topic returns a helpful error, not an exception."""
    await tools.save_note("existing", "Some content.")

    result = await tools.read_notes("nonexistent")

    assert "nonexistent" in result.lower() or "no notes" in result.lower()
    assert "existing" in result  # hints at available topics
