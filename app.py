"""
Adaptive Healthcare Chatbot
Flask Backend with Gemini AI, Emotion Detection & Health Advice
Author: Amisha Sinha
"""

import os
import json
import re
from flask import Flask, render_template, request, jsonify, session
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "healthcare-chatbot-secret-2024")

# ── Configure Gemini API ──────────────────────────────────────────────────────
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    print("⚠️  WARNING: GEMINI_API_KEY not set in .env file!")
else:
    genai.configure(api_key=GEMINI_API_KEY)

# Use Gemini 1.5 Flash (free tier, fast)
model = genai.GenerativeModel("gemini-2.0-flash")

# ── Emotion Keywords (for quick local detection before AI) ───────────────────
EMOTION_KEYWORDS = {
    "anxious":  ["anxious", "anxiety", "nervous", "worried", "panic", "stress", "scared", "fear", "overthinking"],
    "sad":      ["sad", "depressed", "depression", "crying", "hopeless", "lonely", "grief", "unhappy", "down", "low"],
    "angry":    ["angry", "frustrated", "irritated", "furious", "rage", "mad", "annoyed"],
    "happy":    ["happy", "great", "wonderful", "excited", "joy", "good", "amazing", "fantastic", "better"],
    "pain":     ["pain", "hurt", "ache", "sore", "headache", "fever", "nausea", "vomit", "dizzy", "tired", "fatigue"],
    "neutral":  []
}

def detect_emotion_locally(text: str) -> str:
    """Quick keyword-based emotion detection as fallback."""
    text_lower = text.lower()
    for emotion, keywords in EMOTION_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            return emotion
    return "neutral"


def build_system_prompt() -> str:
    """Build the system prompt for the healthcare chatbot."""
    return """You are 'MediCare', a compassionate and intelligent Adaptive Healthcare Chatbot.

Your capabilities:
1. EMOTION DETECTION: Detect the user's emotional state (anxious, sad, angry, happy, pain, neutral) from their message.
2. SYMPTOM COLLECTION: If the user mentions physical symptoms, gently ask follow-up questions (duration, severity 1-10, location).
3. HEALTH ADVICE: Provide practical, evidence-based health tips. Always recommend consulting a doctor for serious issues.
4. MENTAL HEALTH SUPPORT: Offer empathetic responses for emotional distress. Never diagnose mental illness.

Response Format (ALWAYS return valid JSON, no markdown, no extra text):
{
  "emotion": "one of: anxious | sad | angry | happy | pain | neutral",
  "emotion_emoji": "matching emoji",
  "reply": "your compassionate response (2-4 sentences)",
  "health_tips": ["tip 1", "tip 2", "tip 3"],
  "follow_up": "one gentle follow-up question or null",
  "disclaimer": true or false (true if medical advice given)
}

Rules:
- Never diagnose diseases. Always say 'consult a doctor'.
- Be warm, empathetic, non-judgmental.
- Keep replies concise but helpful (under 80 words).
- health_tips: give 2-3 relevant tips, or empty array [] if not applicable.
- For emergencies (chest pain, suicidal thoughts), immediately say: call emergency services / helpline.
- Always respond in the same language as the user (English/Hindi/Hinglish).
"""


def chat_with_gemini(user_message: str, chat_history: list) -> dict:
    """Send message to Gemini and get structured response."""
    
    if not GEMINI_API_KEY:
        return {
            "emotion": "neutral",
            "emotion_emoji": "🤖",
            "reply": "API key not configured. Please add your GEMINI_API_KEY in the .env file.",
            "health_tips": [],
            "follow_up": None,
            "disclaimer": False,
            "error": True
        }

    # Build conversation history for context
    history_text = ""
    for msg in chat_history[-6:]:  # Last 6 messages for context
        role = "User" if msg["role"] == "user" else "MediCare"
        history_text += f"{role}: {msg['content']}\n"

    full_prompt = f"""{build_system_prompt()}

Conversation so far:
{history_text}

User's latest message: {user_message}

Respond ONLY with valid JSON. No markdown code blocks."""

    try:
        response = model.generate_content(full_prompt)
        raw_text = response.text.strip()

        # Strip markdown code blocks if present
        raw_text = re.sub(r"```json\s*", "", raw_text)
        raw_text = re.sub(r"```\s*", "", raw_text)
        raw_text = raw_text.strip()

        # Parse JSON response
        data = json.loads(raw_text)

        # Ensure required fields exist
        data.setdefault("emotion", "neutral")
        data.setdefault("emotion_emoji", "😊")
        data.setdefault("reply", "I'm here to help. Could you tell me more?")
        data.setdefault("health_tips", [])
        data.setdefault("follow_up", None)
        data.setdefault("disclaimer", False)

        return data

    except json.JSONDecodeError:
        # If JSON parse fails, extract plain text reply
        return {
            "emotion": detect_emotion_locally(user_message),
            "emotion_emoji": "💬",
            "reply": response.text[:300] if response.text else "I'm here to help you.",
            "health_tips": [],
            "follow_up": None,
            "disclaimer": False
        }
    except Exception as e:
        return {
            "emotion": "neutral",
            "emotion_emoji": "⚠️",
            "reply": f"Sorry, I encountered an error: {str(e)[:100]}. Please try again.",
            "health_tips": [],
            "follow_up": None,
            "disclaimer": False,
            "error": True
        }


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Render the main chat interface."""
    # Initialize chat history in session
    if "history" not in session:
        session["history"] = []
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """Handle chat messages from the frontend."""
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "No message provided"}), 400

    user_message = data["message"].strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    if len(user_message) > 500:
        return jsonify({"error": "Message too long (max 500 chars)"}), 400

    # Get or initialize session history
    history = session.get("history", [])

    # Add user message to history
    history.append({"role": "user", "content": user_message})

    # Get AI response
    bot_response = chat_with_gemini(user_message, history)

    # Add bot reply to history
    history.append({"role": "bot", "content": bot_response.get("reply", "")})

    # Keep only last 20 messages in session (memory management)
    session["history"] = history[-20:]
    session.modified = True

    return jsonify(bot_response)


@app.route("/clear", methods=["POST"])
def clear_history():
    """Clear chat history."""
    session.pop("history", None)
    return jsonify({"status": "cleared"})


@app.route("/health")
def health_check():
    """Health check endpoint for deployment."""
    return jsonify({
        "status": "ok",
        "api_configured": bool(GEMINI_API_KEY),
        "model": "gemini-1.5-flash"
    })


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    print(f"\n🏥 Adaptive Healthcare Chatbot running on http://localhost:{port}\n")
    app.run(debug=debug, host="0.0.0.0", port=port)
