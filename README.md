# 🏥 Adaptive Healthcare Chatbot

> An AI-powered healthcare chatbot with **emotion detection** and **health advice**, built with Python/Flask and Google Gemini AI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Gemini](https://img.shields.io/badge/Gemini-AI-orange)
![License](https://img.shields.io/badge/License-MIT-purple)

---

## ✨ Features

- 🎭 **Emotion Detection** — Detects anxious, sad, angry, happy, pain, neutral states
- 🩺 **Symptom Analysis** — Gathers symptoms with follow-up questions
- 💡 **Health Tips** — Personalized wellness advice based on context
- 🧘 **Mental Health Support** — Empathetic responses for emotional distress
- 🤖 **Powered by Gemini 1.5 Flash** — Free AI API, no credit card needed
- 📱 **Responsive UI** — Works on mobile & desktop
- ⚡ **Real-time Chat** — Smooth animated chat interface

---

## 🚀 Setup (Local)

### Step 1 — Get FREE Gemini API Key
1. Go to 👉 https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click **"Create API Key"**
4. Copy the key

### Step 2 — Clone / Download Project
```bash
cd adaptive-healthcare-chatbot
```

### Step 3 — Create Virtual Environment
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

### Step 5 — Configure API Key
```bash
# Copy the example env file
cp .env.example .env

# Open .env and paste your Gemini API key:
# GEMINI_API_KEY=your_actual_key_here
```

### Step 6 — Run the App
```bash
python app.py
```

### Step 7 — Open in Browser
```
http://localhost:5000
```

---

## 🌐 Deploy on Render (Free)

1. Push project to GitHub
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. Set environment variable: `GEMINI_API_KEY = your_key`
5. Deploy — get a live URL!

---

## 🗂️ Project Structure

```
adaptive-healthcare-chatbot/
├── app.py                  # Flask backend + Gemini integration
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
├── render.yaml             # Render deployment config
├── templates/
│   └── index.html          # Chat UI
└── static/
    ├── css/
    │   └── style.css       # Dark theme styling
    └── js/
        └── chat.js         # Frontend chat logic
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python + Flask |
| AI Model | Google Gemini 1.5 Flash |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Deployment | Render.com (free tier) |

---

## 👩‍💻 Author

**Amisha Sinha** — B.Tech CSE (Cloud Computing), LPU

---

## ⚠️ Disclaimer

This chatbot is for **informational purposes only** and does not replace professional medical advice. Always consult a qualified healthcare provider for medical concerns.
