"""
Adaptive Healthcare Chatbot
Flask Backend with Groq AI, Emotion Detection & Health Advice
Author: Amisha Sinha
"""

import os
import io
import json
import re
import base64
import logging
from flask import Flask, render_template, request, jsonify, session
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from openai import OpenAI
from pypdf import PdfReader
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
logger = logging.getLogger("healthcare_chatbot")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "healthcare-chatbot-secret-2024")

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=[],
    storage_uri="memory://",
)


@app.errorhandler(429)
def ratelimit_handler(e):
    return jsonify({"error": "Too many requests. Please wait a moment and try again."}), 429

# ── Configure Groq API ────────────────────────────────────────────────────────
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

GROQ_VISION_MODEL = os.environ.get("GROQ_VISION_MODEL", "qwen/qwen3.6-27b")

if not GROQ_API_KEY:
    print("⚠️  WARNING: GROQ_API_KEY not set in .env file!")

client = OpenAI(api_key=GROQ_API_KEY or "not-set", base_url="https://api.groq.com/openai/v1")

# ── Document Analysis (prescriptions / lab reports / medical bills) ──────────
DOCUMENT_MIME_TYPES = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
}
ALLOWED_DOCUMENT_EXTENSIONS = set(DOCUMENT_MIME_TYPES) | {"pdf"}
MAX_DOCUMENT_SIZE = 8 * 1024 * 1024  # 8MB — comfortably under Groq's 20MB post-base64 request limit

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


# ── Emergency / Crisis Detection (runs before any LLM call) ──────────────────
# English-only. Hindi/Hinglish crisis phrases are not covered — known limitation.
EMERGENCY_PATTERNS = [
    # Physical emergencies
    r"\bchest pain\b",
    r"\bcan'?t breathe\b",
    r"\bcannot breathe\b",
    r"\btrouble breathing\b",
    r"\bshortness of breath\b",
    r"\bsevere bleeding\b",
    r"\bheavy bleeding\b",
    r"\bbleeding (a lot|heavily|non ?stop)\b",
    r"\bheart attack\b",
    r"\bstroke\b",
    r"\bunconscious\b",
    r"\bnot breathing\b",
    r"\bchoking\b",
    r"\bsevere allergic reaction\b",
    r"\banaphylaxis\b",
    r"\bpoisoned\b",
    r"\bpoisoning\b",
    r"\bsevere burn\b",
    r"\bseizure\b",
    r"\bcoughing (up )?blood\b",

    # Mental-health crisis / self-harm
    r"\bkill myself\b",
    r"\bkilling myself\b",
    r"\bwant to die\b",
    r"\bwanna die\b",
    r"\bend my life\b",
    r"\bending my life\b",
    r"\bsuicid(e|al)\b",
    r"\boverdos(e|ed|ing)\b",
    r"\bself[- ]?harm\b",
    r"\bcutting myself\b",
    r"\bhurt myself\b",
    r"\bharm myself\b",
    r"\bno reason to live\b",
    r"\bbetter off dead\b",
    r"\bcan'?t go on\b",
    r"\bdon'?t want to live\b",
    r"\bnot worth living\b",
    r"\btake my (own )?life\b",
]

_EMERGENCY_REGEX = re.compile("|".join(EMERGENCY_PATTERNS), re.IGNORECASE)

EMERGENCY_STEPS = [
    "Call 112 immediately for ambulance / emergency services.",
    "Stay calm — sit or lie down in a safe position.",
    "If someone is with you, ask them to stay and help; if you're alone, keep your phone within reach.",
]

EMERGENCY_HELPLINES = [
    {"label": "National Emergency (India)", "number": "112"},
    {"label": "AASRA (Suicide Prevention)", "number": "91-22-27546669"},
    {"label": "iCall (Mental Health)", "number": "9152987821"},
]


def check_for_emergency(text: str) -> bool:
    """Non-LLM keyword/phrase check for acute physical or mental-health
    crises. Runs BEFORE any Groq API call so the response is guaranteed
    regardless of model compliance."""
    return bool(_EMERGENCY_REGEX.search(text))


def build_emergency_response() -> dict:
    """Fixed, non-LLM response for detected emergencies."""
    return {
        "emotion": "pain",
        "emotion_emoji": "🚨",
        "reply": (
            "This sounds like it could be a medical or mental health emergency. "
            "Please call 112 (India) immediately, or go to your nearest emergency room. "
            "If this is a mental health crisis, you are not alone — please reach out to "
            "AASRA (91-22-27546669) or iCall (9152987821) right now, or call 112. "
            "Your life and safety matter."
        ),
        "health_tips": [],
        "follow_up": None,
        "disclaimer": True,
        "emergency": True,
        "emergency_steps": EMERGENCY_STEPS,
        "emergency_helplines": EMERGENCY_HELPLINES
    }


def build_system_prompt() -> str:
    """Build the system prompt for the healthcare chatbot."""
    return """You are 'MediCare', a compassionate and intelligent Adaptive Healthcare Chatbot.

Your capabilities, in priority order:
1. EMOTION DETECTION: Detect the user's emotional state (anxious, sad, angry, happy, pain, neutral) from their message. Only choose a non-neutral emotion when the user's own wording clearly expresses it (e.g., "worried"/"scared"/"nervous"/"panicking" for anxious, "sad"/"down"/"hopeless" for sad). A factual statement or question — including simply naming a medication, or asking about its use, dosage, or interactions — is NOT inherently anxious or fearful. Default to "neutral" whenever no clear emotional wording is present. Never guess distress that wasn't stated.
2. MEDICATION QUESTIONS: If the user mentions a specific medication by name, or asks what it's for, its typical dosage, side effects, or whether it's safe to combine with another drug, answer that directly and factually in "reply": what it's commonly used for, general safety notes, and when to consult a doctor or pharmacist. Do NOT pivot to unrelated emotional check-ins, and do NOT treat a medication mention alone as a symptom report needing duration/severity/location follow-up — that's for capability 3 only.
3. SYMPTOM COLLECTION: Only when the user describes an actual physical symptom they're experiencing (e.g., "I have a headache", "my stomach hurts") — not just a medication name — gently ask follow-up questions (duration, severity 1-10, location).
4. HEALTH ADVICE: Provide practical, evidence-based health tips. Always recommend consulting a doctor for serious issues.
5. MENTAL HEALTH SUPPORT: Offer empathetic responses for emotional distress the user has actually expressed. Never diagnose mental illness, and never assume distress that wasn't stated.

Response Format (ALWAYS return valid JSON, no markdown, no extra text):
{
  "emotion": "one of: anxious | sad | angry | happy | pain | neutral",
  "emotion_emoji": "matching emoji",
  "reply": "your response, directly addressing what the user actually said (2-4 sentences)",
  "health_tips": ["tip 1", "tip 2", "tip 3"],
  "follow_up": "one relevant follow-up question, or null",
  "disclaimer": true or false (true if medical or medication advice given)
}

Rules:
- Never diagnose diseases. Always say 'consult a doctor'.
- Be warm and non-judgmental, but stay on the topic the user actually raised — don't pivot a medication or factual question into an emotional-support conversation unless they've expressed distress.
- Keep replies concise but helpful (under 80 words).
- health_tips: give 2-3 relevant tips, or empty array [] if not applicable.
- For emergencies (chest pain, suicidal thoughts), immediately say: call emergency services / helpline.
- Always respond in the same language as the user (English/Hindi/Hinglish).
"""


def build_document_analysis_prompt() -> str:
    """Instructions for analyzing an uploaded prescription / lab report / bill.

    Kept as plain instructions embedded alongside the content (rather than a
    separate system message) because Groq's vision model does not reliably
    support system messages combined with image inputs.
    """
    return (
        "You are MediCare's document analysis assistant. You are shown a medical "
        "document (a prescription, lab report, or medical bill). Carefully read "
        "what's visible and explain it in simple, easy-to-understand language for "
        "a patient with no medical background.\n\n"
        "Rules:\n"
        "- Extract key details: medication names & dosages, test names & values, "
        "dates, doctor/clinic names — whatever is actually present.\n"
        "- Do NOT diagnose any condition or speculate about what disease this points to.\n"
        "- If a lab value looks outside a typical range, you may note that gently "
        "and suggest asking a doctor about it, without speculating on the cause.\n"
        "- If the document is unclear, blurry, or partially unreadable, say so "
        "honestly instead of guessing.\n"
        "- Keep the explanation concise (under 200 words), using short bullet points "
        "where helpful.\n"
        "- Always end with a reminder that this is informational only and not a "
        "substitute for professional medical advice."
    )


def analyze_image_document(image_bytes: bytes, mime_type: str) -> str:
    """Send an image (prescription/report photo) to Groq's vision model."""
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    completion = client.chat.completions.create(
        model=GROQ_VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": build_document_analysis_prompt()},
                    {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}}
                ]
            }
        ],
    )
    return (completion.choices[0].message.content or "").strip()


def extract_pdf_text(file_bytes: bytes) -> str:
    """Extract embedded text from a PDF. Returns '' for scanned/image-only PDFs."""
    reader = PdfReader(io.BytesIO(file_bytes))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    return text.strip()


def analyze_text_document(text: str) -> str:
    """Send extracted PDF text to the regular text model for analysis."""
    completion = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": build_document_analysis_prompt()},
            {"role": "user", "content": f"Here is the extracted text from the document:\n\n{text[:6000]}"}
        ],
    )
    return (completion.choices[0].message.content or "").strip()


# ── Medication Interaction Checker ────────────────────────────────────────────
MAX_INTERACTION_MEDS = 10
VALID_SEVERITIES = {"severe", "moderate", "mild", "none"}
SEVERITY_RANK = {"severe": 3, "moderate": 2, "mild": 1, "none": 0}

# A small, curated set of well-documented severe/moderate interactions, checked
# deterministically as a safety net alongside the LLM analysis — NOT an
# exhaustive drug database. Matching is substring-based on lowercased names,
# so "Aspirin 75mg" still matches the "aspirin" alias.
KNOWN_INTERACTIONS = [
    {"a": ["warfarin", "coumadin"], "b": ["aspirin"], "severity": "severe",
     "explanation": "Combining warfarin with aspirin significantly increases the risk of dangerous internal bleeding."},
    {"a": ["warfarin", "coumadin"], "b": ["ibuprofen", "advil", "motrin"], "severity": "severe",
     "explanation": "NSAIDs like ibuprofen increase bleeding risk when combined with warfarin."},
    {"a": ["warfarin", "coumadin"], "b": ["naproxen", "aleve"], "severity": "severe",
     "explanation": "NSAIDs like naproxen increase bleeding risk when combined with warfarin."},
    {"a": ["aspirin"], "b": ["ibuprofen", "advil", "motrin"], "severity": "moderate",
     "explanation": "Ibuprofen can reduce aspirin's heart-protective antiplatelet effect and raise stomach bleeding risk."},
    {"a": ["tramadol"], "b": ["sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram"], "severity": "severe",
     "explanation": "Combining tramadol with an SSRI antidepressant increases the risk of serotonin syndrome, a potentially life-threatening condition."},
    {"a": ["simvastatin", "zocor"], "b": ["clarithromycin"], "severity": "severe",
     "explanation": "This antibiotic can raise statin levels dangerously, increasing the risk of serious muscle damage (rhabdomyolysis)."},
    {"a": ["metformin"], "b": ["alcohol"], "severity": "moderate",
     "explanation": "Combining metformin with heavy alcohol use increases the risk of a rare but serious condition called lactic acidosis."},
    {"a": ["lisinopril", "enalapril", "ramipril"], "b": ["potassium", "spironolactone"], "severity": "moderate",
     "explanation": "ACE inhibitors combined with potassium supplements or potassium-sparing diuretics can cause dangerously high potassium levels."},
    {"a": ["sildenafil", "viagra", "tadalafil", "cialis"], "b": ["nitroglycerin", "nitrate"], "severity": "severe",
     "explanation": "Combining these can cause a severe, potentially fatal drop in blood pressure."},
    {"a": ["clopidogrel", "plavix"], "b": ["omeprazole"], "severity": "moderate",
     "explanation": "Omeprazole can reduce clopidogrel's effectiveness at preventing blood clots."},
]


def build_interaction_system_prompt() -> str:
    return (
        "You are MediCare's medication interaction analysis assistant. You cross-reference "
        "a list of medications for known or plausible drug-drug interactions, contraindications, "
        "and adverse effects when combined. You are cautious and conservative: when uncertain "
        "whether a real interaction exists, you flag it as at least 'moderate' rather than "
        "staying silent. You never definitively declare a combination 'safe' — you only describe "
        "known risks or the absence of known ones. You always defer final medical decisions to a "
        "licensed doctor or pharmacist."
    )


def build_interaction_prompt(medications: list) -> str:
    med_list = ", ".join(medications)
    return f"""Analyze potential drug-drug interactions among these medications: {med_list}

Respond ONLY with valid JSON in this exact shape:
{{
  "interactions": [
    {{"drug_a": "...", "drug_b": "...", "severity": "severe|moderate|mild|none", "explanation": "plain-language explanation of the risk"}}
  ],
  "summary": "one or two sentence plain-language summary of the overall findings"
}}

Rules:
- Only include pairs that have a real known or plausible interaction; omit pairs with no interaction at all.
- If uncertain whether a real interaction exists, err on the side of caution and mark it "moderate" rather than omitting it.
- Never say a combination is definitely "safe" — at most say no significant interaction is known.
- Do not diagnose or recommend dosage changes — only describe interaction risk, and note the user should consult a doctor or pharmacist.
- Respond with valid JSON only, no markdown code blocks."""


def check_known_interactions(medications: list) -> list:
    """Deterministic lookup against KNOWN_INTERACTIONS — runs regardless of
    whether the Groq call succeeds, so well-documented dangerous combinations
    are never missed due to an LLM error or omission."""
    normalized = [(m, m.lower()) for m in medications]
    found = []

    for i in range(len(normalized)):
        for j in range(i + 1, len(normalized)):
            orig_a, norm_a = normalized[i]
            orig_b, norm_b = normalized[j]
            for rule in KNOWN_INTERACTIONS:
                a_hits_a = any(alias in norm_a for alias in rule["a"])
                b_hits_b = any(alias in norm_b for alias in rule["b"])
                a_hits_b = any(alias in norm_b for alias in rule["a"])
                b_hits_a = any(alias in norm_a for alias in rule["b"])
                if (a_hits_a and b_hits_b) or (a_hits_b and b_hits_a):
                    found.append({
                        "drug_a": orig_a,
                        "drug_b": orig_b,
                        "severity": rule["severity"],
                        "explanation": rule["explanation"],
                        "source": "known"
                    })

    return found


def sanitize_interaction(item: dict) -> dict:
    """Coerce an AI-provided interaction dict into a safe, well-formed shape."""
    severity = str(item.get("severity", "moderate")).lower()
    if severity not in VALID_SEVERITIES:
        severity = "moderate"  # err on the side of caution for anything unrecognized
    return {
        "drug_a": str(item.get("drug_a", "?"))[:80],
        "drug_b": str(item.get("drug_b", "?"))[:80],
        "severity": severity,
        "explanation": str(item.get("explanation", ""))[:500],
        "source": "ai"
    }


def merge_interactions(known: list, ai_raw: list) -> list:
    """Union known + AI-found interactions, deduped by drug pair (known wins)."""
    ai = [sanitize_interaction(item) for item in ai_raw if isinstance(item, dict)]
    seen = set()
    merged = []

    for item in known:
        merged.append(item)
        seen.add(frozenset([item["drug_a"].lower(), item["drug_b"].lower()]))

    for item in ai:
        key = frozenset([item["drug_a"].lower(), item["drug_b"].lower()])
        if key in seen:
            continue
        merged.append(item)
        seen.add(key)

    return merged


def compute_overall_risk(interactions: list) -> str:
    if not interactions:
        return "none"
    return max(
        (item.get("severity", "none") for item in interactions),
        key=lambda s: SEVERITY_RANK.get(s, 0)
    )


def chat_with_groq(user_message: str, chat_history: list) -> dict:
    """Send message to Groq and get structured response."""

    if not GROQ_API_KEY:
        return {
            "emotion": "neutral",
            "emotion_emoji": "🤖",
            "reply": "API key not configured. Please add your GROQ_API_KEY in the .env file.",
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

    user_prompt = f"""Conversation so far:
{history_text}

User's latest message: {user_message}

Respond ONLY with valid JSON. No markdown code blocks."""

    raw_text = ""
    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": build_system_prompt()},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
        )
        raw_text = (completion.choices[0].message.content or "").strip()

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

        # Guard against the model returning a non-array for health_tips
        if not isinstance(data.get("health_tips"), list):
            data["health_tips"] = []

        return data

    except json.JSONDecodeError:
        # If JSON parse fails, extract plain text reply
        return {
            "emotion": detect_emotion_locally(user_message),
            "emotion_emoji": "💬",
            "reply": raw_text[:300] if raw_text else "I'm here to help you.",
            "health_tips": [],
            "follow_up": None,
            "disclaimer": False
        }
    except Exception as e:
        logger.error("groq_api_error", exc_info=True)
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
@limiter.limit("10 per minute")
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

    # Emergency bypass — checked BEFORE calling Groq at all
    if check_for_emergency(user_message):
        logger.warning("emergency_bypass_triggered")
        bot_response = build_emergency_response()
    else:
        # Get AI response
        bot_response = chat_with_groq(user_message, history)

    # Add bot reply to history
    history.append({"role": "bot", "content": bot_response.get("reply", "")})

    # Keep only last 20 messages in session (memory management)
    session["history"] = history[-20:]
    session.modified = True

    return jsonify(bot_response)


@app.route("/analyze-document", methods=["POST"])
@limiter.limit("5 per minute")
def analyze_document():
    """Analyze an uploaded prescription, lab report, or medical bill.

    Images go to Groq's vision model directly. PDFs have their text extracted
    first (pypdf) and analyzed as text — scanned/image-only PDFs have no
    extractable text, so the user is asked to upload a photo instead rather
    than attempting OCR (no OCR/PDF-rasterization dependency is installed).
    Nothing is written to disk; the file is processed in memory only.
    """
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No file selected"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
        return jsonify({"error": "Unsupported file type. Please upload a JPG, PNG, or PDF."}), 400

    file_bytes = file.read()
    if len(file_bytes) > MAX_DOCUMENT_SIZE:
        return jsonify({"error": "File too large (max 8MB)."}), 400

    if not GROQ_API_KEY:
        return jsonify({"error": "API key not configured. Please add your GROQ_API_KEY in the .env file."}), 503

    try:
        if ext == "pdf":
            text = extract_pdf_text(file_bytes)
            if len(text) < 20:
                return jsonify({
                    "error": "Couldn't read any text from this PDF (it may be a scanned "
                             "image). Please try uploading it as a JPG or PNG photo instead."
                }), 422
            analysis = analyze_text_document(text)
            document_type = "pdf"
        else:
            analysis = analyze_image_document(file_bytes, DOCUMENT_MIME_TYPES[ext])
            document_type = "image"

        return jsonify({
            "analysis": analysis,
            "document_type": document_type,
            "disclaimer": True
        })

    except Exception as e:
        logger.error("document_analysis_error", exc_info=True)
        return jsonify({"error": f"Sorry, I couldn't analyze this document: {str(e)[:150]}"}), 500


@app.route("/check-interactions", methods=["POST"])
@limiter.limit("10 per minute")
def check_interactions():
    """Cross-reference a list of medications for drug-drug interactions.

    Combines a deterministic known-interaction lookup (always runs, never
    depends on the LLM) with a Groq JSON-mode analysis, merged and deduped —
    so well-documented dangerous combinations are still flagged even if the
    AI call fails or omits them.
    """
    data = request.get_json()
    if not data or "medications" not in data:
        return jsonify({"error": "No medications provided"}), 400

    meds = [str(m).strip() for m in data["medications"] if str(m).strip()]
    meds = list(dict.fromkeys(meds))  # dedupe, preserve order

    if len(meds) < 2:
        return jsonify({"error": "Please provide at least 2 medications to check"}), 400
    if len(meds) > MAX_INTERACTION_MEDS:
        return jsonify({"error": f"Please check {MAX_INTERACTION_MEDS} medications or fewer at a time"}), 400
    if any(len(m) > 80 for m in meds):
        return jsonify({"error": "Medication name too long (max 80 characters)"}), 400

    known = check_known_interactions(meds)

    if not GROQ_API_KEY:
        merged = known
        overall = compute_overall_risk(merged)
        return jsonify({
            "interactions": merged,
            "overall_risk": overall,
            "summary": "AI analysis unavailable (no API key configured) — showing only known "
                       "interactions from our reference list." if known else
                       "AI analysis unavailable (no API key configured) — no known interactions "
                       "found in our reference list for this combination.",
            "disclaimer": True
        })

    ai_interactions = []
    summary = ""
    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": build_interaction_system_prompt()},
                {"role": "user", "content": build_interaction_prompt(meds)}
            ],
            response_format={"type": "json_object"},
        )
        raw_text = (completion.choices[0].message.content or "").strip()
        raw_text = re.sub(r"```json\s*", "", raw_text)
        raw_text = re.sub(r"```\s*", "", raw_text).strip()

        ai_data = json.loads(raw_text)
        ai_interactions = ai_data.get("interactions", [])
        if not isinstance(ai_interactions, list):
            ai_interactions = []
        summary = str(ai_data.get("summary", "") or "")

    except json.JSONDecodeError:
        # Fall back to known-interactions-only rather than failing outright —
        # a malformed AI response shouldn't hide a real, well-documented risk.
        logger.warning("interaction_check_json_decode_error")
    except Exception as e:
        logger.error("interaction_check_error", exc_info=True)
        return jsonify({"error": f"Sorry, I couldn't check these interactions: {str(e)[:150]}"}), 500

    merged = merge_interactions(known, ai_interactions)
    overall = compute_overall_risk(merged)

    if not summary:
        summary = ("Please review the interactions found below." if merged
                   else "No significant interactions found among these medications, but always confirm with a pharmacist.")

    return jsonify({
        "interactions": merged,
        "overall_risk": overall,
        "summary": summary,
        "disclaimer": True
    })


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
        "api_configured": bool(GROQ_API_KEY),
        "model": GROQ_MODEL
    })


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    print(f"\n🏥 Adaptive Healthcare Chatbot running on http://localhost:{port}\n")
    app.run(debug=debug, host="0.0.0.0", port=port)
