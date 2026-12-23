<h1 align="center">💬 Weebo: Rule-Based Chatbot</h1>
<p align="center"><b>A transparent chatbot with no black box.</b> Regex intent matching, keyword scoring, fallbacks and session memory, with a live panel showing exactly why it replied the way it did.</p>
<p align="center">![Python]</p>

<!-- Add a screenshot or GIF of the app: save it as docs/demo.png, then uncomment the line below -->
<p align="center"><img src="demo.png" width="800" alt="Demo"></p>

## ✨ Features

- 🧠 **"Bot brain" panel**: detected intent, confidence meter and the keywords that matched
- 🗂️ **5 topics**: AI/ML, Python, study tips, careers, plus small talk (greeting, thanks, identity, help)
- 🧵 **Session memory**: remembers your name and continues topics with _"tell me more"_
- 🛟 **Smart fallbacks** that suggest topics instead of dead-ending
- ⚙️ **Data-driven**: add a new topic by editing `app/intents.json`, with no code changes
- 💅 Typing animation, quick-reply chips, responsive custom UI

## 🏗️ How it works

```mermaid
flowchart LR
  A[User message] --> B[Regex matching<br/>per intent] --> C[Score + priority] --> D{Match?}
  D -- yes --> E[Pick next response<br/>+ use memory] --> G[Reply + suggestions]
  D -- no --> F[Fallback + topic chips] --> G
```

- **Score:** each matching pattern adds `1 + number of words matched`, so longer phrases count more.
- **Confidence:** `score / (score + 2)`, which rises as more evidence is found.
- **Priority:** topic intents outrank chit-chat, so _"Hi, what is AI?"_ is answered as an AI question.

## 🚀 Quick start

```bash
git clone https://github.com/YOUR_USERNAME/REPO.git && cd REPO
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000**. Interactive API docs are at `/docs`.

## 🔌 API

| Method | Endpoint      | Description                                                                   |
| ------ | ------------- | ----------------------------------------------------------------------------- |
| POST   | `/api/chat`   | `{session_id, message}` → reply, intent, confidence, matched keywords, memory |
| GET    | `/api/topics` | Intro message and suggested prompts                                           |

## ➕ Add your own topic

Add an entry to `app/intents.json`:

```json
{
  "name": "sports",
  "topic": true,
  "priority": 1,
  "patterns": ["\\b(cricket|football|match)\\b"],
  "responses": ["Sports are great for focus and teamwork!"]
}
```

## 🗂️ Structure

```
app/engine.py        # matching, scoring, memory
app/intents.json     # topics and responses (data, not code)
app/main.py          # FastAPI service
app/static/          # custom chat UI
tests/               # intent, boundary, memory and API tests
```

## 🧪 Tests

`pip install pytest httpx` then `python -m pytest`

## ⚠️ Limitations and next steps

Rule-based bots can't understand paraphrases or typos. Next steps: fuzzy matching, TF-IDF/embedding similarity, or an LLM fallback.

## 📄 Licence

MIT
