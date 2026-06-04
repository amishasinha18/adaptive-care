/**
 * MediCare Healthcare Chatbot — chat.js
 * Handles: UI, API calls, emotion display, message rendering
 */

// ── DOM Elements ──────────────────────────────────────────────────────────────
const chatMessages    = document.getElementById("chatMessages");
const userInput       = document.getElementById("userInput");
const sendBtn         = document.getElementById("sendBtn");
const clearBtn        = document.getElementById("clearBtn");
const charCount       = document.getElementById("charCount");
const emotionEmoji    = document.getElementById("emotionEmoji");
const emotionText     = document.getElementById("emotionText");
const disclaimerModal = document.getElementById("disclaimerModal");
const agreeBtn        = document.getElementById("agreeBtn");
const sidebarToggle   = document.getElementById("sidebarToggle");
const sidebar         = document.querySelector(".sidebar");
const quickSuggestions = document.getElementById("quickSuggestions");

// ── Show Disclaimer on Load ────────────────────────────────────────────────────
window.addEventListener("load", () => {
  if (!localStorage.getItem("medicare_agreed")) {
    disclaimerModal.classList.remove("hidden");
  }
});

agreeBtn.addEventListener("click", () => {
  localStorage.setItem("medicare_agreed", "true");
  disclaimerModal.classList.add("hidden");
  userInput.focus();
});

// ── Sidebar Toggle (mobile) ────────────────────────────────────────────────────
sidebarToggle.addEventListener("click", () => {
  sidebar.classList.toggle("open");
});

// Close sidebar when clicking outside on mobile
document.addEventListener("click", (e) => {
  if (window.innerWidth <= 768 &&
      !sidebar.contains(e.target) &&
      !sidebarToggle.contains(e.target)) {
    sidebar.classList.remove("open");
  }
});

// ── Textarea Auto-resize + Char Counter ───────────────────────────────────────
userInput.addEventListener("input", () => {
  // Auto-resize
  userInput.style.height = "auto";
  userInput.style.height = Math.min(userInput.scrollHeight, 120) + "px";

  // Char count
  const len = userInput.value.length;
  charCount.textContent = `${len}/500`;
  charCount.style.color = len > 450 ? "#f85149" : "var(--text-muted)";
});

// ── Enter to send (Shift+Enter = new line) ─────────────────────────────────────
userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
});

sendBtn.addEventListener("click", handleSend);

// ── Quick suggestion chips ─────────────────────────────────────────────────────
function sendQuick(btn) {
  userInput.value = btn.textContent.trim().replace(/^[^\s]+\s/, ""); // remove emoji
  handleSend();
  // Hide chips after first use
  quickSuggestions.style.display = "none";
}

// ── Clear Chat ─────────────────────────────────────────────────────────────────
clearBtn.addEventListener("click", async () => {
  if (!confirm("Clear chat history?")) return;

  try {
    await fetch("/clear", { method: "POST" });
  } catch (_) {}

  // Remove all messages except welcome
  const msgs = chatMessages.querySelectorAll(".message:not(#welcomeMsg)");
  msgs.forEach(m => m.remove());

  // Reset emotion
  updateEmotion("neutral", "😊");

  // Show chips again
  quickSuggestions.style.display = "flex";
  userInput.focus();
});

// ── Main Send Handler ─────────────────────────────────────────────────────────
async function handleSend() {
  const text = userInput.value.trim();
  if (!text) return;

  // Append user message
  appendMessage("user", text);

  // Clear input
  userInput.value = "";
  userInput.style.height = "auto";
  charCount.textContent = "0/500";

  // Disable send while waiting
  setSendState(false);

  // Show typing indicator
  const typingEl = showTyping();

  try {
    const response = await fetch("/chat", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ message: text })
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status}`);
    }

    const data = await response.json();

    // Remove typing indicator
    typingEl.remove();

    // Render bot response
    appendBotMessage(data);

    // Update emotion in sidebar
    if (data.emotion && data.emotion_emoji) {
      updateEmotion(data.emotion, data.emotion_emoji);
    }

  } catch (err) {
    typingEl.remove();
    appendMessage("bot-error", `⚠️ Connection error: ${err.message}. Make sure the Flask server is running.`);
  }

  setSendState(true);
  scrollToBottom();
  userInput.focus();
}

// ── Append User / Simple Bot Message ─────────────────────────────────────────
function appendMessage(role, text) {
  const isUser = role === "user";
  const isError = role === "bot-error";

  const div = document.createElement("div");
  div.className = `message ${isUser ? "user-message" : "bot-message"}`;

  div.innerHTML = `
    <div class="message-avatar">${isUser ? "You" : "🏥"}</div>
    <div class="message-content">
      <div class="message-bubble" ${isError ? 'style="border-color:rgba(248,81,73,0.4)"' : ""}>
        <p>${escapeHtml(text)}</p>
      </div>
      <span class="message-time">${getTime()}</span>
    </div>
  `;

  chatMessages.appendChild(div);
  scrollToBottom();
}

// ── Append Full Bot Response (with tips, disclaimer) ─────────────────────────
function appendBotMessage(data) {
  const div = document.createElement("div");
  div.className = "message bot-message";

  // Health tips HTML
  let tipsHtml = "";
  if (data.health_tips && data.health_tips.length > 0) {
    const items = data.health_tips
      .map(t => `<li>${escapeHtml(t)}</li>`)
      .join("");
    tipsHtml = `
      <div class="health-tips-card">
        <h4>💡 Health Tips</h4>
        <ul>${items}</ul>
      </div>`;
  }

  // Follow-up question
  let followUpHtml = "";
  if (data.follow_up) {
    followUpHtml = `<p style="margin-top:8px; color:var(--accent); font-style:italic;">${escapeHtml(data.follow_up)}</p>`;
  }

  // Disclaimer tag
  const disclaimerHtml = data.disclaimer
    ? `<span class="disclaimer-tag">ℹ️ Consult a doctor for medical concerns</span>`
    : "";

  div.innerHTML = `
    <div class="message-avatar">🏥</div>
    <div class="message-content">
      <div class="message-bubble">
        <p>${escapeHtml(data.reply || "I'm here to help.")}</p>
        ${followUpHtml}
        ${tipsHtml}
        ${disclaimerHtml}
      </div>
      <span class="message-time">${getTime()}</span>
    </div>
  `;

  chatMessages.appendChild(div);
  scrollToBottom();
}

// ── Typing Indicator ──────────────────────────────────────────────────────────
function showTyping() {
  const div = document.createElement("div");
  div.className = "message bot-message typing-indicator";
  div.innerHTML = `
    <div class="message-avatar">🏥</div>
    <div class="message-content">
      <div class="message-bubble">
        <div class="typing-dots">
          <span></span><span></span><span></span>
        </div>
      </div>
    </div>
  `;
  chatMessages.appendChild(div);
  scrollToBottom();
  return div;
}

// ── Update Emotion Sidebar ────────────────────────────────────────────────────
const EMOTION_COLORS = {
  anxious: "#d29922",
  sad:     "#58a6ff",
  angry:   "#f85149",
  happy:   "#3fb950",
  pain:    "#db6d28",
  neutral: "#7d8590"
};

function updateEmotion(emotion, emoji) {
  emotionEmoji.textContent = emoji;
  emotionText.textContent  = emotion.charAt(0).toUpperCase() + emotion.slice(1);
  emotionText.style.color  = EMOTION_COLORS[emotion] || "var(--primary)";

  // Animate emoji
  emotionEmoji.style.transform = "scale(1.4)";
  setTimeout(() => { emotionEmoji.style.transform = "scale(1)"; }, 300);
  emotionEmoji.style.transition = "transform 0.3s ease";
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function scrollToBottom() {
  requestAnimationFrame(() => {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  });
}

function setSendState(enabled) {
  sendBtn.disabled = !enabled;
  userInput.disabled = !enabled;
}

function getTime() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
