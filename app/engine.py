"""Rule-based chatbot engine: regex intent matching, scoring and session memory."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

INTENTS_PATH = Path(__file__).with_name("intents.json")
NAME_RE = re.compile(r"\bmy name is (\w+)", re.IGNORECASE)


@dataclass
class Session:
    name: str | None = None
    last_topic: str | None = None
    turns: int = 0
    cursor: dict[str, int] = field(default_factory=dict)  # next response index per intent


@dataclass(frozen=True)
class Reply:
    text: str
    intent: str | None
    confidence: float
    matched: list[str]
    suggestions: list[str]


class Chatbot:
    def __init__(self, path: Path = INTENTS_PATH):
        cfg = json.loads(path.read_text(encoding="utf-8"))
        self.intro: str = cfg["intro"]
        self.default_suggestions: list[str] = cfg["default_suggestions"]
        self.fallbacks: list[str] = cfg["fallbacks"]
        self.intents = {i["name"]: i for i in cfg["intents"]}
        self._patterns = {n: [re.compile(p, re.IGNORECASE) for p in i["patterns"]] for n, i in self.intents.items()}

    def classify(self, text: str) -> tuple[str | None, float, list[str]]:
        """Score every intent by its keyword matches; longer matches score higher."""
        scores: dict[str, tuple[int, list[str]]] = {}
        for name, patterns in self._patterns.items():
            hits = [m.group(0) for p in patterns if (m := p.search(text))]
            if hits:
                scores[name] = (sum(1 + len(h.split()) for h in hits), hits)
        if not scores:
            return None, 0.0, []
        best = max(scores, key=lambda n: (self.intents[n].get("priority", 0), scores[n][0]))
        score, hits = scores[best]
        return best, round(score / (score + 2), 2), hits

    def respond(self, text: str, s: Session) -> Reply:
        s.turns += 1
        if m := NAME_RE.search(text):
            s.name = m.group(1).capitalize()
        intent, conf, hits = self.classify(text)
        if intent == "more":  # continue the last topic
            intent = s.last_topic or "help"
        if intent is None:
            return Reply(self.fallbacks[s.turns % len(self.fallbacks)], None, 0.0, [], self.default_suggestions)
        data = self.intents[intent]
        i = s.cursor.get(intent, 0)
        s.cursor[intent] = i + 1
        if data.get("topic"):
            s.last_topic = intent
        reply = data["responses"][i % len(data["responses"])].replace("{name}", s.name or "there")
        return Reply(reply, intent, conf, hits, data.get("suggestions", self.default_suggestions))
