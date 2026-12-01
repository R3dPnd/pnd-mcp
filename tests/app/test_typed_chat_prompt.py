"""ollama.chat_prompt — text-chat-only instructions (typed replies can be
longer than spoken ones) plus today's date, appended after the persona's
base prompt. Unset, the prompt is exactly as before (Dann needs no edits)."""

import datetime as dt

import pytest

from app.services import chat_service


@pytest.fixture()
def cfg_with(tmp_path, monkeypatch):
    def _write(extra: str = "") -> dict:
        p = tmp_path / "config.yaml"
        p.write_text("ollama:\n  system_prompt: BASE PROMPT\n" + extra + "agents: []\n")
        monkeypatch.setenv("PND_CONFIG_PATH", str(p))
        return chat_service.load_config()
    return _write


def test_without_chat_prompt_the_prompt_is_unchanged(cfg_with):
    assert chat_service._build_system_prompt(cfg_with()) == "BASE PROMPT"


def test_chat_prompt_follows_the_base_prompt_with_todays_date(cfg_with, monkeypatch):
    monkeypatch.setattr(chat_service, "_today", lambda: dt.date(2026, 12, 1))
    prompt = chat_service._build_system_prompt(cfg_with("  chat_prompt: ANSWER IN FULL\n"))
    assert prompt.startswith("BASE PROMPT\n\nTYPED CHAT")
    assert "Today is Tuesday, December 1, 2026." in prompt
    assert "ANSWER IN FULL" in prompt


def test_chat_prompt_comes_before_focus_area_notes(cfg_with, monkeypatch):
    monkeypatch.setattr(chat_service, "read_focus_area_context", lambda name: "NOTE BODY")
    prompt = chat_service._build_system_prompt(cfg_with("  chat_prompt: ANSWER IN FULL\n"), focus_area="career")
    assert prompt.index("ANSWER IN FULL") < prompt.index("NOTE BODY")


def test_today_is_the_local_date():
    assert chat_service._today() == dt.date.today()
