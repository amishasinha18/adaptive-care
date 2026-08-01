<div align="center">

# 🏥 Adaptive Healthcare Chatbot

### Your AI-powered companion for symptoms, medications, and everyday wellness — built on Groq.

*MediCare listens, understands, and responds — detecting how you feel, answering medication questions directly,*
*catching dangerous drug interactions, and reading your prescriptions — all wrapped in a modern, glassmorphic UI.*

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-AI-F55036?logo=lightning&logoColor=white)
![Tests](https://img.shields.io/badge/tests-44%20passing-2ea44f)
![License](https://img.shields.io/badge/License-MIT-purple)

### [**🚀 Live Demo →**](https://adaptive-healthcare-chatbot.vercel.app/)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-adaptive--healthcare--chatbot.vercel.app-2ea44f?logo=vercel&logoColor=white&style=for-the-badge)](https://adaptive-healthcare-chatbot.vercel.app/)

</div>

---

## ✨ Features

### 💬 Adaptive Conversation
- 🎭 **Emotion Detection** — reads the user's actual wording rather than defaulting to a generic mood; only flags anxious/sad/angry/pain when the text clearly expresses it
- 🩺 **Symptom Analysis** — gently asks follow-up questions (duration, severity, location) for described physical symptoms
- 💊 **Medication Q&A** — mentioning a drug by name gets a direct, factual answer (use, dosage, safety) instead of being redirected into an unrelated conversation
- 💡 **Health Tips** — 2–3 practical, evidence-based tips attached to relevant replies
- 🧘 **Mental Health Support** — empathetic responses for distress the user has actually expressed, never assumed
- 🚨 **Emergency SOS Banner** — a curated keyword/phrase detector runs *before* any AI call, so a crisis message (chest pain, suicidal ideation, etc.) instantly triggers a high-visibility banner with action steps and tap-to-call helpline numbers — no dependency on model behavior

### 💊 Medication Management
- **Medication Manager** — add medications with name, dosage, and one or more reminder times (morning/afternoon/evening/night presets or a custom time); edit or delete anytime
- **Reminders** — while the tab is open, a background check fires a toast + browser notification when a scheduled time hits, deduped so it only fires once per medication per day. Stored entirely in your browser (`localStorage`) — no account, no server-side data
- **Drug Interaction Checker** — select 2+ tracked medications (or type in ad-hoc drug names without saving them) and check for interactions. Combines a Groq-powered analysis with a curated safety-net list of well-documented severe interactions (e.g. warfarin + aspirin) that's checked deterministically regardless of what the AI says. Results are color-coded by risk — 🔴 severe, 🟡 moderate, 🔵 mild — always with a disclaimer to consult a doctor or pharmacist

### 📎 Prescription & Lab Report Analysis
- Attach a photo (JPG/PNG) or PDF of a prescription, lab report, or medical bill directly in the chat
- Images are analyzed by Groq's vision model; PDFs have their text extracted and analyzed as text (scanned/image-only PDFs are politely declined with a suggestion to upload a photo instead)
- Every result carries a prominent "informational only, not a diagnosis" disclaimer, and nothing is ever written to disk — files are processed in memory and discarded

### 🎨 Modern UI/UX
- **Glassmorphism design** — frosted, translucent panels (sidebar, topbar, cards, modals) with layered shadows and an ambient gradient backdrop for real depth
- 💡 **Daily Health Tip Banner** — a wellness tip or motivational quote that rotates automatically once a day, with a manual "next tip" button and a dismiss option
- 🌗 **Light/Dark Theme** — toggle with persisted preference, flash-free on load
- ⬇️ **Export Chat** — download the conversation as a text file
- 📋 **Copy-to-clipboard** on any bot reply, ⬆️ **scroll-to-bottom** button on long conversations, toast notifications for quick actions
- 📱 Fully responsive — works cleanly on mobile and desktop

---

## 📸 Screenshots / Visual Preview

> _Screenshots coming soon — drop your own into `docs/screenshots/` and update the paths below. Suggested shots: the main chat view in dark & light theme, the Medication Manager modal, and the Drug Interaction Checker results._

<div align="center">

| Chat — Dark Theme | Chat — Light Theme |
|:---:|:---:|
| ![Dark theme screenshot placeholder](docs/screenshots/chat-dark.png) | ![Light theme screenshot placeholder](docs/screenshots/chat-light.png) |

| Medication Manager | Drug Interaction Checker |
|:---:|:---:|
| ![Medication Manager screenshot placeholder](docs/screenshots/medication-manager.png) | ![Interaction Checker screenshot placeholder](docs/screenshots/interaction-checker.png) |

</div>

---

## 🛡️ Safety Design Notes

This is a portfolio/learning project, not a certified medical device. A few things worth knowing about how it's built:

- **Emergency detection is keyword-based, not AI-based**, specifically so it doesn't depend on the LLM behaving correctly — but it's English-only; Hindi/Hinglish crisis phrasing isn't covered.
- **The drug interaction safety-net list is a small curated set** of well-documented severe interactions, not an exhaustive pharmaceutical database — the Groq-powered analysis is the primary coverage, the curated list is a deterministic backstop.
- **Every AI-generated health response includes a disclaimer** to consult a licensed doctor or pharmacist; the app never diagnoses conditions.

---

## 🚀 Setup (Local)

### Step 1 — Get a Groq API Key
1. Go to 👉 https://console.groq.com/keys
2. Sign in / create a Groq account
3. Create an API key and copy it

### Step 2 — Clone the Project
```bash
git clone https://github.com/amishasinha18/adaptive-healthcare-chatbot.git
cd adaptive-healthcare-chatbot
```

### Step 3 — Create a Virtual Environment
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### Step 4 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Configure Environment Variables
```bash
cp .env.example .env
```
Then open `.env` and fill in your key:
```
GROQ_API_KEY=your_actual_key_here
```
See [Environment Variables](#environment-variables) below for what each setting does.

### Step 6 — Run the App
```bash
python app.py
```

### Step 7 — Open in Browser
```
http://localhost:5000
```

---

## 🧪 Running Tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

The test suite mocks all Groq API calls (no network access or API key needed to run it) and covers the chat pipeline, emergency detection, document analysis, and the drug interaction checker.

---

## 🌐 Deploy on Render (Free)

1. Push the project to GitHub (already done if you're reading this from the repo)
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo — `render.yaml` in this repo configures the build/start commands automatically
4. Set the environment variable `GROQ_API_KEY` to your key (the dashboard will prompt for it since it's marked `sync: false`)
5. Deploy — you'll get a live URL

---

## 🔑 Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GROQ_API_KEY` | ✅ Yes | — | Your Groq API key. Without it, the app runs but replies with a "not configured" message. |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | Text model used for chat, document-text analysis, and interaction checking. |
| `GROQ_VISION_MODEL` | No | `qwen/qwen3.6-27b` | Vision model used to analyze uploaded prescription/report images. |
| `SECRET_KEY` | No | a hardcoded dev default | Flask session signing key — set a real random value in production. |
| `FLASK_DEBUG` | No | `true` | Set to `false` in production. |
| `PORT` | No | `5000` | Port the dev server binds to (Render sets this automatically). |

---

## 🔌 API Endpoints

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/` | Renders the chat UI |
| `POST` | `/chat` | Send a message, get a structured JSON reply (emotion, tips, disclaimer, etc.) — rate-limited to 10/min |
| `POST` | `/analyze-document` | Upload a prescription/report (JPG, PNG, or PDF) for analysis — rate-limited to 5/min |
| `POST` | `/check-interactions` | Check 2–10 medications for drug-drug interactions |
| `POST` | `/clear` | Clear the server-side conversation history |
| `GET` | `/health` | Health check — reports whether the API key is configured and which model is active |

---

## 🗂️ Project Structure

```
adaptive-healthcare-chatbot/
├── app.py                  # Flask backend: chat, emergency detection, document analysis, interaction checker
├── requirements.txt        # Runtime dependencies
├── requirements-dev.txt    # + pytest, for running the test suite
├── .env.example            # Environment variable template
├── .gitignore
├── render.yaml             # Render deployment config
├── tests/
│   └── test_app.py         # Unit tests (mocked Groq calls, no API key needed)
├── templates/
│   └── index.html          # Chat UI, medication manager modal, disclaimer modal
└── static/
    ├── css/
    │   └── style.css       # Glassmorphism dark/light theme styling
    └── js/
        └── chat.js         # Chat logic, medication manager, reminders, uploads
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python + Flask + Flask-Limiter |
| AI | Groq — Llama 3.3 70B (text/JSON mode) + a vision model (image analysis) |
| PDF Parsing | pypdf |
| Frontend | HTML5 + CSS3 (glassmorphism) + Vanilla JS — no frontend framework or build step |
| Testing | pytest |
| Deployment | Render.com (free tier) via gunicorn |

---

## ⚠️ Disclaimer

This chatbot is for **informational purposes only** and does not replace professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider or pharmacist for medical concerns, before starting or stopping any medication, or before combining medications. In a medical emergency, call your local emergency number immediately (112 in India).

---

<div align="center">

### 👩‍💻 Author

**Amisha Sinha**
B.Tech CSE (Cloud Computing), Lovely Professional University

[![GitHub](https://img.shields.io/badge/GitHub-amishasinha18-181717?logo=github&logoColor=white)](https://github.com/amishasinha18)

<br>

**Made with ❤️ for better, more accessible healthcare conversations.**

If this project helped you, consider giving it a ⭐ on GitHub!

[⬆ Back to top](#adaptive-healthcare-chatbot)

</div>
