/* ============================================================
   app.js — VideoDrop Frontend
   Handles: URL input, preview, download, toasts, mobile nav
   ============================================================ */

"use strict";

/* ── Toast helper (global — used in history.html too) ───────── */
window.showToast = function(msg, type = "info", duration = 3800) {
  const icons = { success: "✓", error: "✕", info: "ℹ" };
  const root  = document.getElementById("toast-root");
  if (!root) return;
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.innerHTML = `<span style="font-weight:700;flex-shrink:0">${icons[type]}</span>
                  <span>${msg}</span>`;
  root.appendChild(el);
  setTimeout(() => {
    el.style.opacity   = "0";
    el.style.transform = "translateX(110%)";
    el.style.transition = "all 0.3s";
    setTimeout(() => el.remove(), 300);
  }, duration);
};

/* ── Mobile nav ─────────────────────────────────────────────── */
const mobileBtn    = document.getElementById("mobileBtn");
const mobileDrawer = document.getElementById("mobileDrawer");
if (mobileBtn && mobileDrawer) {
  mobileBtn.addEventListener("click", () => {
    mobileDrawer.classList.toggle("open");
  });
  document.addEventListener("click", (e) => {
    if (!mobileBtn.contains(e.target) && !mobileDrawer.contains(e.target)) {
      mobileDrawer.classList.remove("open");
    }
  });
}

/* ── Only run downloader logic on the index page ────────────── */
const urlInput    = document.getElementById("urlInput");
if (!urlInput) return; // stop here for history page

const fetchBtn    = document.getElementById("fetchBtn");
const dlVideoBtn  = document.getElementById("dlVideoBtn");
const dlAudioBtn  = document.getElementById("dlAudioBtn");
const pasteBtn    = document.getElementById("pasteBtn");
const inlineError = document.getElementById("inlineError");
const previewArea = document.getElementById("previewArea");
const progressWrap= document.getElementById("progressWrap");
const progressFill= document.getElementById("progressFill");
const progressLabel=document.getElementById("progressLabel");
const resultBox   = document.getElementById("resultBox");
const resultAgain = document.getElementById("resultAgain");

let metaFetched   = false;   // true once preview loaded
let currentUrl    = "";

/* ── Paste from clipboard ────────────────────────────────────── */
pasteBtn?.addEventListener("click", async () => {
  try {
    const text = await navigator.clipboard.readText();
    if (text) {
      urlInput.value = text.trim();
      urlInput.dispatchEvent(new Event("input"));
      showToast("Pasted from clipboard.", "info", 1800);
    }
  } catch {
    showToast("Clipboard access denied. Paste manually (Ctrl+V).", "error");
  }
});

/* ── On URL input change — reset state ───────────────────────── */
urlInput.addEventListener("input", () => {
  resetToInput();
});

urlInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") fetchBtn.click();
});

/* ── FETCH / PREVIEW ─────────────────────────────────────────── */
fetchBtn.addEventListener("click", async () => {
  const url = urlInput.value.trim();
  if (!url) { showError("Please paste a video URL first."); return; }
  if (!url.startsWith("http")) { showError("URL must start with http:// or https://"); return; }

  currentUrl = url;
  clearError();
  showProgress("Fetching video info…", 20);

  try {
    const res  = await fetch("/api/info", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ url }),
    });
    const data = await res.json();

    if (!res.ok) {
      hideProgress();
      showError(data.error || "Could not fetch video info.");
      return;
    }

    hideProgress();
    showPreview(data);
    metaFetched = true;

    // Reveal download buttons
    fetchBtn.hidden    = true;
    dlVideoBtn.hidden  = false;
    dlAudioBtn.hidden  = !data.has_audio;

  } catch (err) {
    hideProgress();
    showError("Network error. Is the server running?");
  }
});

/* ── DOWNLOAD ─────────────────────────────────────────────────── */
async function doDownload(audio_only) {
  clearError();
  showProgress(audio_only ? "Extracting audio…" : "Downloading video…", 30);

  // Animate progress bar
  let pct = 30;
  const timer = setInterval(() => {
    pct = Math.min(pct + Math.random() * 8, 85);
    progressFill.style.width = pct + "%";
  }, 700);

  try {
    const res  = await fetch("/api/download", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ url: currentUrl, audio_only }),
    });
    const data = await res.json();

    clearInterval(timer);

    if (!res.ok) {
      hideProgress();
      showError(data.error || "Download failed.");
      return;
    }

    progressFill.style.width = "100%";
    setTimeout(() => {
      hideProgress();
      showResult(data);
      showToast(`"${data.title.slice(0,40)}…" saved successfully!`, "success");
    }, 400);

  } catch (err) {
    clearInterval(timer);
    hideProgress();
    showError("Network error during download.");
  }
}

dlVideoBtn.addEventListener("click", () => doDownload(false));
dlAudioBtn.addEventListener("click", () => doDownload(true));

/* ── Reset ───────────────────────────────────────────────────── */
resultAgain.addEventListener("click", () => {
  urlInput.value = "";
  resetToInput();
  urlInput.focus();
});

function resetToInput() {
  metaFetched = false;
  clearError();
  previewArea.hidden  = true;
  progressWrap.hidden = true;
  resultBox.hidden    = true;
  fetchBtn.hidden     = false;
  dlVideoBtn.hidden   = true;
  dlAudioBtn.hidden   = true;
  progressFill.style.width = "0%";
}

/* ── UI helpers ──────────────────────────────────────────────── */
function showError(msg) {
  inlineError.textContent = msg;
  inlineError.hidden      = false;
}
function clearError() { inlineError.hidden = true; }

function showProgress(label, pct = 0) {
  progressLabel.textContent    = label;
  progressFill.style.width     = pct + "%";
  progressWrap.hidden          = false;
  resultBox.hidden             = true;
}
function hideProgress() { progressWrap.hidden = true; }

function showPreview(data) {
  document.getElementById("previewPlatform").textContent  = data.platform || "";
  document.getElementById("previewTitle").textContent     = data.title    || "Untitled";
  document.getElementById("previewUploader").textContent  = data.uploader ? `👤 ${data.uploader}` : "";
  document.getElementById("previewDuration").textContent  = data.duration || "";

  const thumb = document.getElementById("previewThumb");
  if (data.thumbnail) {
    thumb.src    = data.thumbnail;
    thumb.hidden = false;
  } else {
    thumb.hidden = true;
  }
  previewArea.hidden = false;
}

function showResult(data) {
  document.getElementById("resultTitle").textContent = data.title || "Download complete";
  const meta = [
    data.platform,
    data.media_type === "audio" ? "Audio (MP3)" : "Video (MP4)",
    data.duration,
    data.filesize,
  ].filter(Boolean).join(" · ");
  document.getElementById("resultMeta").textContent = meta;

  resultBox.hidden    = false;
  previewArea.hidden  = true;
  dlVideoBtn.hidden   = true;
  dlAudioBtn.hidden   = true;
  fetchBtn.hidden     = true;
}
