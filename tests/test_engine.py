import pytest
from fastapi.testclient import TestClient

from app.engine import Chatbot, Session
from app.main import app

bot = Chatbot()


@pytest.mark.parametrize("text,intent", [
    ("What is machine learning?", "ai"), ("how do I debug my python code", "python"),
    ("tips for exams", "study"), ("help me with my resume", "career"),
    ("hello", "greeting"), ("Hi, what is AI?", "ai"), ("bye", "goodbye"), ("thanks a lot", "thanks"),
])
def test_intents(text, intent):
    assert bot.classify(text)[0] == intent


def test_word_boundaries():
    assert bot.classify("this is chilly")[0] is None  # 'hi' inside words must not match


def test_fallback():
    r = bot.respond("zzzz qqqq", Session())
    assert r.intent is None and r.suggestions


def test_memory_and_follow_up():
    s = Session()
    assert "Priya" in bot.respond("my name is priya", s).text
    first = bot.respond("what is ai", s).text
    assert bot.respond("tell me more", s).text != first  # continues the topic
    assert "Priya" in bot.respond("hello", s).text


def test_api():
    c = TestClient(app)
    r = c.post("/api/chat", json={"session_id": "abcdefgh", "message": "python tips"})
    assert r.status_code == 200 and r.json()["intent"] == "python"
    assert c.post("/api/chat", json={"session_id": "abcdefgh", "message": "   "}).status_code == 422
    assert c.get("/api/topics").json()["suggestions"]
