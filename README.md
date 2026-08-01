<div align="center">

# Adaptive Healthcare Chatbot

### An AI-powered healthcare companion for symptom discussion, medication management, and everyday wellness — built on Groq.

*MediCare interprets user input accurately, answers medication questions directly, flags dangerous drug*
*interactions, and analyzes prescriptions and lab reports — delivered through a modern, glassmorphic interface.*

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-AI-F55036?logo=lightning&logoColor=white)
![Tests](https://img.shields.io/badge/tests-44%20passing-2ea44f)
![License](https://img.shields.io/badge/License-MIT-purple)

[**View Live Demo**](https://adaptive-care.vercel.app/)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-adaptive--care.vercel.app-2ea44f?logo=vercel&logoColor=white&style=for-the-badge)](https://adaptive-care.vercel.app/)

</div>

---

## Table of Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Safety Design Notes](#safety-design-notes)
- [Setup](#setup-local)
- [Running Tests](#running-tests)
- [Deployment](#deployment-vercel)
- [Environment Variables](#environment-variables)
- [API Endpoints](#api-endpoints)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Disclaimer](#disclaimer)
- [Author](#author)

---

## Features

### Adaptive Conversation
- **Emotion Detection** — reads the user's actual wording rather than defaulting to a generic mood; only flags anxious, sad, angry, or pain when the text clearly expresses it
- **Symptom Analysis** — gently asks follow-up questions (duration, severity, location) for described physical symptoms
- **Medication Q&A** — mentioning a drug by name returns a direct, factual answer (use, dosage, safety) instead of redirecting to an unrelated topic
- **Health Tips** — two to three practical, evidence-based tips attached to relevant replies
- **Mental Health Support** — empathetic responses for distress the user has actually expressed, never assumed
- **Emergency Alert System** — a curated keyword and phrase detector runs before any AI call, so a crisis message (chest pain, suicidal ideation, etc.) instantly triggers a high-visibility alert with action steps and one-tap helpline numbers, independent of model behavior

### Medication Management
- **Medication Manager** — add medications with name, dosage, and one or more reminder times (preset times of day or a custom time); edit or delete at any point
- **Reminders** — while the browser tab is open, a background check triggers a notification when a scheduled time is reached, deduplicated so it fires once per medication per day. Stored entirely in the browser (`localStorage`) — no account and no server-side data
- **Drug Interaction Checker** — select two or more tracked medications, or enter drug names ad hoc, to check for interactions. Combines a Groq-powered analysis with a curated safety-net list of well-documented severe interactions (for example, warfarin and aspirin) that is checked deterministically regardless of the AI output. Results are risk-rated (Severe, Moderate, Mild) and always include a disclaimer to consult a doctor or pharmacist

### Prescription and Lab Report Analysis
- Attach a photo (JPG or PNG) or a PDF of a prescription, lab report, or medical bill directly in the chat
- Images are analyzed using Groq's vision model; PDFs have their text extracted and analyzed as text (scanned or image-only PDFs are declined with a suggestion to upload a photo instead)
- Every result includes a clear "informational only, not a diagnosis" disclaimer, and no file is ever written to disk — uploads are processed in memory and discarded

### Interface
- **Glassmorphism design** — translucent, frosted panels (sidebar, top bar, cards, modals) with layered shadows and an ambient gradient background
- **Daily Health Tip** — a wellness tip or motivational quote that rotates automatically each day, with a manual "next tip" control and a dismiss option
- **Light and Dark Theme** — togglable with a persisted preference
- **Chat Export** — download the conversation as a text file
- **Copy-to-clipboard** on bot replies, a scroll-to-bottom control for long conversations, and toast notifications for quick actions
- Fully responsive across mobile and desktop

---

## Screenshots

> Screenshots to be added — place image files in `docs/screenshots/` and update the paths below. Suggested captures: the main chat view in dark and light theme, the Medication Manager, and the Drug Interaction Checker results.

<div align="center">

| Chat — Dark Theme | Chat — Light Theme |
|:---:|:---:|
| ![Dark theme screenshot placeholder](docs/screenshots/chat-dark.png) | ![Light theme screenshot placeholder](docs/screenshots/chat-light.png) |

| Medication Manager | Drug Interaction Checker |
|:---:|:---:|
| ![Medication Manager screenshot placeholder](docs/screenshots/medication-manager.png) | ![Interaction Checker screenshot placeholder](docs/screenshots/interaction-checker.png) |

</div>

---

## Safety Design Notes

This is a portfolio and learning project, not a certified medical device. A few implementation details are worth noting:

- **Emergency detection is keyword-based, not AI-based**, so it does not depend on the language model behaving correctly. It is currently English-only; Hindi and Hinglish crisis phrasing are not covered.
- **The drug interaction safety-net list is a small, curated set** of well-documented severe interactions, not an exhaustive pharmaceutical database. The Groq-powered analysis provides the primary coverage; the curated list is a deterministic backstop.
- **Every AI-generated health response includes a disclaimer** to consult a licensed doctor or pharmacist. The application does not diagnose conditions.

---

## Setup (Local)

### Step 1 — Obtain a Groq API Key
1. Visit [console.groq.com/keys](https://console.groq.com/keys)
2. Sign in or create a Groq account
3. Create an API key and copy it

### Step 2 — Clone the Repository
```bash
git clone https://github.com/amishasinha18/adaptive-care.git
cd adaptive-care
```

### Step 3 — Create a Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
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
Open `.env` and set your key:
```
GROQ_API_KEY=your_actual_key_here
```
See [Environment Variables](#environment-variables) for the full list of settings.

### Step 6 — Run the Application
```bash
python app.py
```

### Step 7 — Open in a Browser
```
http://localhost:5000
```

---

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

The test suite mocks all Groq API calls, so no network access or API key is required to run it. Coverage includes the chat pipeline, emergency detection, document analysis, and the drug interaction checker.

---

## Deployment (Vercel)

The [live demo](https://adaptive-care.vercel.app/) runs on Vercel. `vercel.json` in this repository configures the deployment — Vercel's Python runtime (`@vercel/python`) runs the Flask `app` object in `app.py` directly as a serverless function.

### Option A — Vercel Dashboard
1. Push changes to GitHub (already done if you are reading this from the repository)
2. Go to [vercel.com](https://vercel.com) and select **Add New → Project**
3. Import the GitHub repository — Vercel detects `vercel.json` automatically
4. Under **Environment Variables**, add:
   - `GROQ_API_KEY` — required
   - `SECRET_KEY` — any random string, used to sign session cookies
   - Optionally, `GROQ_MODEL` and `GROQ_VISION_MODEL` to override the defaults
5. Select **Deploy** to receive a live URL

### Option B — Vercel CLI
```bash
npm install -g vercel
vercel login
vercel                 # first deployment — follow the prompts
vercel env add GROQ_API_KEY
vercel env add SECRET_KEY
vercel --prod          # redeploy to production with the environment variables applied
```

### Notes on Running This Application on Vercel
- **Rate limiting is best-effort, not guaranteed.** Flask-Limiter uses in-memory storage here, which is reliable on a single long-running process but not across Vercel's stateless, auto-scaling functions, since each instance maintains its own counter. This is acceptable for a demo; a production deployment requiring strict rate limiting should back the limiter with Redis or Vercel KV.
- **Chat history is unaffected.** It is stored in a signed cookie via Flask's default session backend, not server memory, so it is naturally compatible with a serverless environment.
- **Function timeouts.** Vercel's Hobby plan caps execution at 10 seconds by default (configurable up to 60 seconds via `maxDuration` in `vercel.json`). Groq's text responses are typically fast, but document or image analysis on a large file may occasionally take longer.

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GROQ_API_KEY` | Yes | — | Groq API key. Without it, the application runs but responds with a "not configured" message. |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | Text model used for chat, document-text analysis, and interaction checking. |
| `GROQ_VISION_MODEL` | No | `qwen/qwen3.6-27b` | Vision model used to analyze uploaded prescription and report images. |
| `SECRET_KEY` | No | Hardcoded development default | Flask session-signing key. Set a real random value in production. |
| `FLASK_DEBUG` | No | `true` | Set to `false` in production. |
| `PORT` | No | `5000` | Port the local development server binds to (`python app.py`). Not used on Vercel, which manages ports automatically. |

---

## API Endpoints

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/` | Renders the chat interface |
| `POST` | `/chat` | Sends a message and returns a structured JSON reply (emotion, tips, disclaimer, etc.); rate-limited to 10 requests per minute |
| `POST` | `/analyze-document` | Uploads a prescription or report (JPG, PNG, or PDF) for analysis; rate-limited to 5 requests per minute |
| `POST` | `/check-interactions` | Checks 2–10 medications for drug-drug interactions |
| `POST` | `/clear` | Clears the server-side conversation history |
| `GET` | `/health` | Health check endpoint; reports whether the API key is configured and which model is active |

---

## Project Structure

```
adaptive-care/
├── app.py                  # Flask backend: chat, emergency detection, document analysis, interaction checker
├── requirements.txt        # Runtime dependencies
├── requirements-dev.txt    # Adds pytest, for running the test suite
├── .env.example             # Environment variable template
├── .gitignore
├── vercel.json              # Vercel deployment configuration
├── tests/
│   └── test_app.py          # Unit tests (mocked Groq calls, no API key required)
├── templates/
│   └── index.html           # Chat interface, medication manager modal, disclaimer modal
└── static/
    ├── css/
    │   └── style.css        # Glassmorphism dark/light theme styling
    └── js/
        └── chat.js          # Chat logic, medication manager, reminders, file uploads
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask, Flask-Limiter |
| AI | Groq — Llama 3.3 70B (text and JSON mode) and a vision model for image analysis |
| PDF Parsing | pypdf |
| Frontend | HTML5, CSS3 (glassmorphism), vanilla JavaScript — no frontend framework or build step |
| Testing | pytest |
| Deployment | Vercel (serverless, via `@vercel/python`) |

---

## Disclaimer

This chatbot is for **informational purposes only** and does not replace professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider or pharmacist regarding medical concerns, and before starting, stopping, or combining any medication. In a medical emergency, contact local emergency services immediately (112 in India).

---

<div align="center">

### Author

**Amisha Sinha**
B.Tech, Computer Science and Engineering (Cloud Computing), Lovely Professional University

[![GitHub](https://img.shields.io/badge/GitHub-amishasinha18-181717?logo=github&logoColor=white)](https://github.com/amishasinha18)

<br>

If you find this project useful, please consider starring the repository.

[Back to top](#adaptive-healthcare-chatbot)

</div>
