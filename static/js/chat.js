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
const themeToggle     = document.getElementById("themeToggle");
const exportBtn       = document.getElementById("exportBtn");
const severityBox     = document.getElementById("severityBox");
const severityTrack   = document.getElementById("severityTrack");
const emergencyBanner      = document.getElementById("emergencyBanner");
const emergencyBannerClose = document.getElementById("emergencyBannerClose");
const emergencySteps       = document.getElementById("emergencySteps");
const emergencyHelplines   = document.getElementById("emergencyHelplines");
const toastContainer       = document.getElementById("toastContainer");
const scrollBottomBtn      = document.getElementById("scrollBottomBtn");
const documentInput   = document.getElementById("documentInput");
const attachBtn       = document.getElementById("attachBtn");
const filePreview     = document.getElementById("filePreview");
const filePreviewName = document.getElementById("filePreviewName");
const removeFileBtn   = document.getElementById("removeFileBtn");
const medicationModal   = document.getElementById("medicationModal");
const openMedManagerBtn = document.getElementById("openMedManagerBtn");
const closeMedModalBtn  = document.getElementById("closeMedModalBtn");
const medicationForm    = document.getElementById("medicationForm");
const medName           = document.getElementById("medName");
const medDosage         = document.getElementById("medDosage");
const medTimePreset     = document.getElementById("medTimePreset");
const medTimeCustom     = document.getElementById("medTimeCustom");
const addMedTimeBtn     = document.getElementById("addMedTimeBtn");
const medTimeChips      = document.getElementById("medTimeChips");
const medSubmitBtn      = document.getElementById("medSubmitBtn");
const medicationList    = document.getElementById("medicationList");
const clearAllMedsBtn   = document.getElementById("clearAllMedsBtn");
const interactionMedSelect   = document.getElementById("interactionMedSelect");
const interactionExtraDrug   = document.getElementById("interactionExtraDrug");
const addInteractionDrugBtn  = document.getElementById("addInteractionDrugBtn");
const interactionExtraChips  = document.getElementById("interactionExtraChips");
const checkInteractionsBtn   = document.getElementById("checkInteractionsBtn");
const interactionResults     = document.getElementById("interactionResults");
const dailyTipBanner  = document.getElementById("dailyTipBanner");
const dailyTipText    = document.getElementById("dailyTipText");
const nextTipBtn      = document.getElementById("nextTipBtn");
const dismissTipBtn   = document.getElementById("dismissTipBtn");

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

// ── Theme Toggle ────────────────────────────────────────────────────────────────
function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  themeToggle.textContent = theme === "light" ? "☀️" : "🌙";
}

applyTheme(document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark");

themeToggle.addEventListener("click", () => {
  const next = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
  localStorage.setItem("medicare_theme", next);
  applyTheme(next);
});

// ── Daily Health Tip Banner ────────────────────────────────────────────────────
const DAILY_TIPS = [
  "💧 Drink a glass of water first thing in the morning to kickstart your metabolism.",
  "🚶 A 10-minute walk after meals can help regulate blood sugar levels.",
  "😴 Aim for 7-9 hours of sleep — it's when your body repairs itself.",
  "🥦 Try to fill half your plate with vegetables at your next meal.",
  "🧘 Just 5 minutes of deep breathing can lower stress hormones.",
  "📵 Give your eyes a break: follow the 20-20-20 rule (every 20 min, look 20 feet away for 20 seconds).",
  "🦷 Brushing for a full 2 minutes, twice a day, makes a real difference.",
  "🌞 A few minutes of sunlight in the morning helps regulate your sleep cycle.",
  "🧴 Sunscreen isn't just for summer — UV rays are present year-round.",
  "🥤 Swapping one sugary drink a day for water can add up to real health gains.",
  "🪑 Stand up and stretch every 30-60 minutes if you sit for long periods.",
  "🧂 Try to be mindful of sodium — most of it comes from processed foods, not the salt shaker.",
  "❤️ Regular check-ups catch problems early — don't skip your annual physical.",
  "🫁 Practice deep belly breathing to fully oxygenate your lungs and calm your nervous system.",
  "🤝 Strong social connections are linked to better long-term health outcomes.",
  "📖 Reading before bed (instead of scrolling) can improve sleep quality.",
  "🍎 An apple a day won't cure everything, but fiber-rich fruit is genuinely great for gut health.",
  "💪 Even light strength training twice a week helps maintain bone density as you age.",
  "🧊 Cold water on your face can help calm a racing mind during a stressful moment.",
  "🎯 Small, consistent habits beat big, unsustainable changes — start with just one.",
  "\"Take care of your body. It's the only place you have to live.\" — Jim Rohn",
  "\"Health is not valued until sickness comes.\" — Thomas Fuller",
  "\"The greatest wealth is health.\" — Virgil",
  "\"A calm mind brings inner strength and self-confidence.\" — Dalai Lama",
  "\"Small steps every day lead to big changes over time.\""
];

function getDailyTipIndex() {
  const daysSinceEpoch = Math.floor(Date.now() / 86400000);
  return daysSinceEpoch % DAILY_TIPS.length;
}

let currentTipIndex = getDailyTipIndex();

function setTipText(index, animate) {
  const show = () => { dailyTipText.textContent = DAILY_TIPS[index]; };
  if (!animate) {
    show();
    return;
  }
  dailyTipText.classList.add("fading");
  setTimeout(() => {
    show();
    dailyTipText.classList.remove("fading");
  }, 150);
}

function todayDateStr() {
  return new Date().toISOString().slice(0, 10);
}

(function initDailyTipBanner() {
  if (localStorage.getItem("medicare_tip_dismissed_date") === todayDateStr()) {
    return; // stays dismissed until a new day rolls the tip over
  }
  setTipText(currentTipIndex, false);
  dailyTipBanner.style.display = "flex";
})();

nextTipBtn.addEventListener("click", () => {
  currentTipIndex = (currentTipIndex + 1) % DAILY_TIPS.length;
  setTipText(currentTipIndex, true);
});

dismissTipBtn.addEventListener("click", () => {
  dailyTipBanner.style.display = "none";
  localStorage.setItem("medicare_tip_dismissed_date", todayDateStr());
});

// ── Emergency SOS Banner ─────────────────────────────────────────────────────
function showEmergencyBanner(data) {
  const steps = data.emergency_steps || [];
  emergencySteps.textContent = steps.join(" ");

  const helplines = data.emergency_helplines || [];
  emergencyHelplines.innerHTML = helplines
    .map(h => {
      const dialNumber = String(h.number).replace(/[^0-9+]/g, "");
      return `<a class="emergency-helpline-btn" href="tel:${dialNumber}">📞 ${escapeHtml(h.label)}: ${escapeHtml(h.number)}</a>`;
    })
    .join("");

  emergencyBanner.style.display = "block";
}

emergencyBannerClose.addEventListener("click", () => {
  emergencyBanner.style.display = "none";
});

// Escape dismisses the emergency banner (not the disclaimer modal — that
// requires an explicit acknowledgement click by design).
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && emergencyBanner.style.display !== "none") {
    emergencyBanner.style.display = "none";
  }
});

// ── Toast Notifications ───────────────────────────────────────────────────────
function showToast(message, icon = "✅") {
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.textContent = `${icon} ${message}`;
  toastContainer.appendChild(toast);
  setTimeout(() => toast.remove(), 2500);
}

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
  charCount.classList.toggle("char-count-danger", len > 450);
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

  // Reset severity trend
  severityHistory = [];
  severityTrack.innerHTML = "";
  severityBox.style.display = "none";

  // Show chips again
  quickSuggestions.style.display = "flex";
  userInput.focus();

  showToast("Chat cleared", "🗑️");
});

// ── Chat Export ───────────────────────────────────────────────────────────────
function bubbleToText(bubble) {
  const parts = [];
  bubble.childNodes.forEach(node => {
    if (node.nodeType !== 1) return;
    if (node.classList.contains("health-tips-card")) {
      parts.push("Health Tips:");
      node.querySelectorAll("li").forEach(li => parts.push(`  - ${li.textContent.trim()}`));
    } else {
      const t = node.textContent.trim();
      if (t) parts.push(t);
    }
  });
  return parts.join("\n");
}

exportBtn.addEventListener("click", () => {
  const messages = chatMessages.querySelectorAll(".message:not(.typing-indicator)");
  let transcript = `MediCare Chat Transcript — ${new Date().toLocaleString()}\n${"=".repeat(50)}\n\n`;

  messages.forEach(msg => {
    const bubble = msg.querySelector(".message-bubble");
    if (!bubble) return;
    const speaker = msg.classList.contains("user-message") ? "You" : "MediCare";
    const time = msg.querySelector(".message-time")?.textContent || "";
    transcript += `[${time}] ${speaker}:\n${bubbleToText(bubble)}\n\n`;
  });

  const blob = new Blob([transcript], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `medicare-chat-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.txt`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);

  showToast("Chat exported", "⬇️");
});

// ── Prescription / Lab Report Upload ──────────────────────────────────────────
const ALLOWED_DOCUMENT_EXTENSIONS = ["jpg", "jpeg", "png", "pdf"];
const MAX_DOCUMENT_SIZE = 8 * 1024 * 1024; // 8MB, mirrors the backend limit
let attachedFile = null;

attachBtn.addEventListener("click", () => documentInput.click());

documentInput.addEventListener("change", () => {
  const file = documentInput.files[0];
  if (!file) return;

  const ext = file.name.includes(".") ? file.name.split(".").pop().toLowerCase() : "";
  if (!ALLOWED_DOCUMENT_EXTENSIONS.includes(ext)) {
    showToast("Please upload a JPG, PNG, or PDF file", "⚠️");
    documentInput.value = "";
    return;
  }
  if (file.size > MAX_DOCUMENT_SIZE) {
    showToast("File too large (max 8MB)", "⚠️");
    documentInput.value = "";
    return;
  }

  attachedFile = file;
  filePreviewName.textContent = `📎 ${file.name}`;
  filePreview.style.display = "flex";
});

removeFileBtn.addEventListener("click", () => {
  attachedFile = null;
  documentInput.value = "";
  filePreview.style.display = "none";
});

function appendDocumentAnalysis(data) {
  const div = document.createElement("div");
  div.className = "message bot-message";
  const analysisText = data.analysis || "I couldn't analyze this document.";

  div.innerHTML = `
    <div class="message-avatar">🔬</div>
    <div class="message-content">
      <div class="message-bubble document-analysis-message">
        <p>${escapeHtml(analysisText).replace(/\n/g, "<br>")}</p>
        <span class="disclaimer-tag">⚠️ AI analysis only — not a medical diagnosis. Always consult a doctor.</span>
      </div>
      <div class="message-footer">
        <span class="message-time">${getTime()}</span>
        <button class="message-copy-btn" aria-label="Copy analysis text">📋 Copy</button>
      </div>
    </div>
  `;

  chatMessages.appendChild(div);
  scrollToBottom(true);

  const copyBtn = div.querySelector(".message-copy-btn");
  copyBtn.addEventListener("click", () => {
    navigator.clipboard.writeText(analysisText).then(() => {
      copyBtn.textContent = "✅ Copied";
      setTimeout(() => { copyBtn.textContent = "📋 Copy"; }, 1500);
    });
  });
}

async function handleSendDocument() {
  const file = attachedFile;
  const caption = userInput.value.trim();

  appendMessage("user", `📎 Uploaded: ${file.name}${caption ? "\n" + caption : ""}`);

  userInput.value = "";
  userInput.style.height = "auto";
  charCount.textContent = "0/500";
  attachedFile = null;
  documentInput.value = "";
  filePreview.style.display = "none";

  setSendState(false);
  const typingEl = showTyping();

  try {
    const formData = new FormData();
    formData.append("file", file);
    if (caption) formData.append("message", caption);

    const response = await fetch("/analyze-document", { method: "POST", body: formData });

    if (!response.ok) {
      let serverMessage = `Server error: ${response.status}`;
      try {
        const errBody = await response.json();
        if (errBody && errBody.error) serverMessage = errBody.error;
      } catch (_) {}
      throw new Error(serverMessage);
    }

    const data = await response.json();
    typingEl.remove();
    appendDocumentAnalysis(data);

  } catch (err) {
    typingEl.remove();
    appendMessage("bot-error", `⚠️ ${err.message}`);
  }

  setSendState(true);
  scrollToBottom(true);
  userInput.focus();
}

// ── Main Send Handler ─────────────────────────────────────────────────────────
async function handleSend() {
  if (attachedFile) {
    return handleSendDocument();
  }

  const text = userInput.value.trim();
  if (!text) return;

  // Cancel any in-flight reply reveal from a previous message
  revealToken++;
  if (revealTimer) {
    clearTimeout(revealTimer);
    revealTimer = null;
  }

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
      let serverMessage = `Server error: ${response.status}`;
      try {
        const errBody = await response.json();
        if (errBody && errBody.error) serverMessage = errBody.error;
      } catch (_) {}
      throw new Error(serverMessage);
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

    // Update symptom severity trend, if the backend provided one
    if (data.severity !== undefined && data.severity !== null) {
      recordSeverity(data.severity);
    }

    // Emergency SOS banner
    if (data.emergency) {
      showEmergencyBanner(data);
    }

  } catch (err) {
    typingEl.remove();
    appendMessage("bot-error", `⚠️ Connection error: ${err.message}. Make sure the Flask server is running.`);
  }

  setSendState(true);
  scrollToBottom(true);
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
  scrollToBottom(true);
}

// ── Append Full Bot Response (with tips, disclaimer) ─────────────────────────
const REVEAL_MS_PER_CHAR = 18;
let revealTimer = null;
let revealToken = 0;

function appendBotMessage(data) {
  const myToken = ++revealToken;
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
        <p class="reveal-text"></p>
        ${followUpHtml}
        ${tipsHtml}
        ${disclaimerHtml}
      </div>
      <div class="message-footer">
        <span class="message-time">${getTime()}</span>
        <button class="message-copy-btn" aria-label="Copy message text">📋 Copy</button>
      </div>
    </div>
  `;

  chatMessages.appendChild(div);
  scrollToBottom(true);

  const plain = data.reply || "I'm here to help.";

  const copyBtn = div.querySelector(".message-copy-btn");
  copyBtn.addEventListener("click", () => {
    navigator.clipboard.writeText(plain).then(() => {
      copyBtn.textContent = "✅ Copied";
      setTimeout(() => { copyBtn.textContent = "📋 Copy"; }, 1500);
    });
  });

  // Reveal the reply text progressively; a new outgoing message bumps
  // revealToken and cancels this via the myToken check.
  const target = div.querySelector(".reveal-text");
  let i = 0;
  (function tick() {
    if (myToken !== revealToken) return;
    i++;
    target.textContent = plain.slice(0, i);
    scrollToBottom();
    if (i < plain.length) {
      revealTimer = setTimeout(tick, REVEAL_MS_PER_CHAR);
    }
  })();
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
  scrollToBottom(true);
  return div;
}

// ── Medication Manager ────────────────────────────────────────────────────────
const MED_STORAGE_KEY = "medicare_medications";
const TIME_PRESET_LABELS = {
  "08:00": "🌅 Morning",
  "13:00": "🌞 Afternoon",
  "18:00": "🌆 Evening",
  "22:00": "🌙 Night"
};

let medications = [];
try {
  medications = JSON.parse(localStorage.getItem(MED_STORAGE_KEY) || "[]");
} catch (_) {
  medications = [];
}

let medTimesDraft = [];
let editingMedId = null;

function saveMedications() {
  localStorage.setItem(MED_STORAGE_KEY, JSON.stringify(medications));
}

function timeLabel(value) {
  return TIME_PRESET_LABELS[value] || `⏱️ ${value}`;
}

function renderMedTimeChips() {
  medTimeChips.innerHTML = medTimesDraft
    .map((t, i) => `<span class="med-time-chip">${timeLabel(t)} (${t}) <button type="button" data-index="${i}" aria-label="Remove time">✕</button></span>`)
    .join("");

  medTimeChips.querySelectorAll("button").forEach(btn => {
    btn.addEventListener("click", () => {
      medTimesDraft.splice(Number(btn.dataset.index), 1);
      renderMedTimeChips();
    });
  });
}

medTimePreset.addEventListener("change", () => {
  medTimeCustom.style.display = medTimePreset.value === "custom" ? "block" : "none";
});

addMedTimeBtn.addEventListener("click", () => {
  const value = medTimePreset.value === "custom" ? medTimeCustom.value : medTimePreset.value;
  if (!value) {
    showToast("Pick a time first", "⚠️");
    return;
  }
  if (medTimesDraft.includes(value)) {
    showToast("That time is already added", "⚠️");
    return;
  }
  medTimesDraft.push(value);
  renderMedTimeChips();
});

function resetMedForm() {
  medicationForm.reset();
  medTimesDraft = [];
  medTimeCustom.style.display = "none";
  editingMedId = null;
  medSubmitBtn.textContent = "Save Medication";
  renderMedTimeChips();
}

function renderMedicationList() {
  if (medications.length === 0) {
    medicationList.innerHTML = `<p class="medication-empty">No medications added yet.</p>`;
    renderInteractionMedSelect();
    return;
  }

  medicationList.innerHTML = medications.map(med => `
    <div class="medication-item" data-id="${med.id}">
      <div class="medication-item-info">
        <strong>${escapeHtml(med.name)}</strong>
        <span>${escapeHtml(med.dosage)}</span>
        <div class="medication-item-times">${med.times.map(t => timeLabel(t)).join(" · ")}</div>
      </div>
      <div class="medication-item-actions">
        <button type="button" class="med-edit-btn" aria-label="Edit ${escapeHtml(med.name)}">✏️</button>
        <button type="button" class="med-delete-btn" aria-label="Delete ${escapeHtml(med.name)}">🗑️</button>
      </div>
    </div>
  `).join("");

  medicationList.querySelectorAll(".med-edit-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const id = btn.closest(".medication-item").dataset.id;
      startEditMedication(id);
    });
  });

  medicationList.querySelectorAll(".med-delete-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const id = btn.closest(".medication-item").dataset.id;
      deleteMedication(id);
    });
  });

  renderInteractionMedSelect();
}

function startEditMedication(id) {
  const med = medications.find(m => m.id === id);
  if (!med) return;

  editingMedId = id;
  medName.value = med.name;
  medDosage.value = med.dosage;
  medTimesDraft = [...med.times];
  renderMedTimeChips();
  medSubmitBtn.textContent = "Update Medication";
  medName.focus();
}

function deleteMedication(id) {
  const med = medications.find(m => m.id === id);
  if (!med || !confirm(`Delete ${med.name} from your medication list?`)) return;

  medications = medications.filter(m => m.id !== id);
  saveMedications();
  renderMedicationList();
  showToast("Medication deleted", "🗑️");
}

function requestNotificationPermissionOnce() {
  if ("Notification" in window && Notification.permission === "default") {
    Notification.requestPermission();
  }
}

medicationForm.addEventListener("submit", (e) => {
  e.preventDefault();

  const name = medName.value.trim();
  const dosage = medDosage.value.trim();

  if (!name || !dosage) {
    showToast("Please fill in medication name and dosage", "⚠️");
    return;
  }
  if (medTimesDraft.length === 0) {
    showToast("Add at least one reminder time", "⚠️");
    return;
  }

  if (editingMedId) {
    const med = medications.find(m => m.id === editingMedId);
    med.name = name;
    med.dosage = dosage;
    med.times = [...medTimesDraft];
  } else {
    medications.push({
      id: (crypto.randomUUID ? crypto.randomUUID() : `med_${Date.now()}_${Math.random().toString(36).slice(2)}`),
      name,
      dosage,
      times: [...medTimesDraft]
    });
  }

  saveMedications();
  renderMedicationList();
  resetMedForm();
  requestNotificationPermissionOnce();
  showToast("Medication saved", "💊");
});

clearAllMedsBtn.addEventListener("click", () => {
  if (medications.length === 0) return;
  if (!confirm("Clear all saved medications?")) return;

  medications = [];
  saveMedications();
  renderMedicationList();
  showToast("All medications cleared", "🗑️");
});

function openMedModal() {
  medicationModal.classList.remove("hidden");
  renderMedicationList();
}

function closeMedModal() {
  medicationModal.classList.add("hidden");
  resetMedForm();
  interactionExtraDrugs = [];
  interactionExtraChips.innerHTML = "";
  interactionExtraDrug.value = "";
  interactionResults.style.display = "none";
  interactionResults.innerHTML = "";
}

openMedManagerBtn.addEventListener("click", openMedModal);
closeMedModalBtn.addEventListener("click", closeMedModal);

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !medicationModal.classList.contains("hidden")) {
    closeMedModal();
  }
});

renderMedTimeChips();

// ── Medication Reminders ──────────────────────────────────────────────────────
const REMINDER_LOG_KEY = "medicare_fired_reminders";

function todayStr() {
  return new Date().toISOString().slice(0, 10);
}

function loadFiredReminders() {
  let fired = {};
  try {
    fired = JSON.parse(localStorage.getItem(REMINDER_LOG_KEY) || "{}");
  } catch (_) {
    fired = {};
  }
  // Prune anything not from today so this doesn't grow forever
  const today = todayStr();
  const pruned = {};
  Object.keys(fired).forEach(key => {
    if (key.startsWith(today)) pruned[key] = true;
  });
  return pruned;
}

let firedReminders = loadFiredReminders();

function checkMedicationReminders() {
  const now = new Date();
  const hhmm = now.toTimeString().slice(0, 5);
  const today = todayStr();

  medications.forEach(med => {
    med.times.forEach(t => {
      if (t !== hhmm) return;
      const key = `${today}_${med.id}_${t}`;
      if (firedReminders[key]) return;

      firedReminders[key] = true;
      localStorage.setItem(REMINDER_LOG_KEY, JSON.stringify(firedReminders));

      showToast(`Time to take ${med.name} (${med.dosage})`, "💊");
      if ("Notification" in window && Notification.permission === "granted") {
        new Notification("💊 Medication Reminder", { body: `${med.name} — ${med.dosage}` });
      }
    });
  });
}

setInterval(checkMedicationReminders, 30000);

// ── Medication Interaction Checker ────────────────────────────────────────────
let interactionExtraDrugs = [];

function renderInteractionMedSelect() {
  if (medications.length === 0) {
    interactionMedSelect.innerHTML = `<p class="interaction-med-select-empty">Add medications above to select them here, or type drug names below.</p>`;
    return;
  }

  interactionMedSelect.innerHTML = medications.map(med => `
    <label>
      <input type="checkbox" class="interaction-med-checkbox" value="${escapeHtml(med.name)}" />
      ${escapeHtml(med.name)} <span style="color:var(--text-muted);">(${escapeHtml(med.dosage)})</span>
    </label>
  `).join("");
}

function renderInteractionExtraChips() {
  interactionExtraChips.innerHTML = interactionExtraDrugs
    .map((drug, i) => `<span class="drug-chip">${escapeHtml(drug)} <button type="button" data-index="${i}" aria-label="Remove ${escapeHtml(drug)}">✕</button></span>`)
    .join("");

  interactionExtraChips.querySelectorAll("button").forEach(btn => {
    btn.addEventListener("click", () => {
      interactionExtraDrugs.splice(Number(btn.dataset.index), 1);
      renderInteractionExtraChips();
    });
  });
}

addInteractionDrugBtn.addEventListener("click", () => {
  const value = interactionExtraDrug.value.trim();
  if (!value) return;
  if (interactionExtraDrugs.some(d => d.toLowerCase() === value.toLowerCase())) {
    showToast("That drug is already added", "⚠️");
    return;
  }
  interactionExtraDrugs.push(value);
  interactionExtraDrug.value = "";
  renderInteractionExtraChips();
});

interactionExtraDrug.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    addInteractionDrugBtn.click();
  }
});

function severityLabel(severity) {
  const labels = { severe: "🔴 Severe", moderate: "🟡 Moderate", mild: "🔵 Mild", none: "🟢 None" };
  return labels[severity] || severity;
}

function renderInteractionResults(data) {
  const risk = data.overall_risk || "none";
  const interactions = data.interactions || [];

  const cardsHtml = interactions.map(item => `
    <div class="interaction-card risk-${item.severity}">
      <strong>${severityLabel(item.severity)} — ${escapeHtml(item.drug_a)} + ${escapeHtml(item.drug_b)}</strong>
      ${escapeHtml(item.explanation)}
    </div>
  `).join("");

  interactionResults.innerHTML = `
    <div class="interaction-summary risk-${risk}">
      Overall risk: ${severityLabel(risk)} — ${escapeHtml(data.summary || "")}
    </div>
    ${cardsHtml}
    <span class="interaction-disclaimer">⚠️ This check is for informational purposes only and is not a substitute for professional medical advice. Always consult a qualified doctor or pharmacist before starting, stopping, or combining medications.</span>
  `;
  interactionResults.style.display = "block";
}

function renderInteractionError(message) {
  interactionResults.innerHTML = `
    <div class="interaction-summary risk-moderate">⚠️ ${escapeHtml(message)}</div>
    <span class="interaction-disclaimer">⚠️ This check is for informational purposes only and is not a substitute for professional medical advice. Always consult a qualified doctor or pharmacist before starting, stopping, or combining medications.</span>
  `;
  interactionResults.style.display = "block";
}

checkInteractionsBtn.addEventListener("click", async () => {
  const selected = Array.from(medicationModal.querySelectorAll(".interaction-med-checkbox:checked"))
    .map(cb => cb.value);
  const allDrugs = [...new Set([...selected, ...interactionExtraDrugs])];

  if (allDrugs.length < 2) {
    showToast("Select or add at least 2 medications to check", "⚠️");
    return;
  }

  checkInteractionsBtn.disabled = true;
  checkInteractionsBtn.textContent = "Checking…";

  try {
    const response = await fetch("/check-interactions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ medications: allDrugs })
    });

    const data = await response.json();

    if (!response.ok) {
      renderInteractionError(data.error || `Server error: ${response.status}`);
    } else {
      renderInteractionResults(data);
    }
  } catch (err) {
    renderInteractionError(`Connection error: ${err.message}`);
  }

  checkInteractionsBtn.disabled = false;
  checkInteractionsBtn.textContent = "🔍 Check Interactions";
});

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

// ── Symptom Severity Trend ───────────────────────────────────────────────────
const SEVERITY_MAX_POINTS = 15;
let severityHistory = [];

function severityColor(score) {
  if (score <= 3) return "#3fb950";
  if (score <= 6) return "#d29922";
  return "#f85149";
}

function recordSeverity(score) {
  const n = Math.max(1, Math.min(10, Number(score)));
  if (Number.isNaN(n)) return;

  severityHistory.push(n);
  if (severityHistory.length > SEVERITY_MAX_POINTS) severityHistory.shift();

  severityBox.style.display = "block";
  severityTrack.innerHTML = severityHistory
    .map(s => `<div class="severity-bar" style="height:${s * 3.4}px; background:${severityColor(s)};" title="Severity ${s}/10"></div>`)
    .join("");
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function isNearBottom() {
  return chatMessages.scrollHeight - chatMessages.scrollTop - chatMessages.clientHeight < 80;
}

function scrollToBottom(force = false) {
  if (!force && !isNearBottom()) return;
  requestAnimationFrame(() => {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  });
}

// ── Scroll-to-Bottom Button ───────────────────────────────────────────────────
chatMessages.addEventListener("scroll", () => {
  scrollBottomBtn.style.display = isNearBottom() ? "none" : "block";
});

scrollBottomBtn.addEventListener("click", () => {
  scrollToBottom(true);
  scrollBottomBtn.style.display = "none";
});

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
