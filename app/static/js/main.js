/* CloudVault — main.js */

/* ── Theme Toggle ─────────────────────────────────── */
const html = document.documentElement;

function applyTheme(t) {
  html.setAttribute("data-theme", t);
  localStorage.setItem("nv_theme", t);
  const btn = document.getElementById("themeToggle");
  if (!btn) return;
  const icon = btn.querySelector("[data-lucide]");
  if (icon) { icon.setAttribute("data-lucide", t === "dark" ? "sun" : "moon"); lucide.createIcons(); }
}

const savedTheme = localStorage.getItem("nv_theme") || "dark";
applyTheme(savedTheme);

document.getElementById("themeToggle")?.addEventListener("click", () => {
  applyTheme(html.getAttribute("data-theme") === "dark" ? "light" : "dark");
});

/* ── Sidebar Mobile Toggle ────────────────────────── */
document.getElementById("sidebarToggle")?.addEventListener("click", () => {
  document.getElementById("sidebar")?.classList.toggle("open");
});

/* ── View Toggle (grid ↔ list) ─────────────────────── */
let isGrid = true;
document.getElementById("viewToggle")?.addEventListener("click", function () {
  isGrid = !isGrid;
  document.getElementById("fileGrid")?.classList.toggle("list-view", !isGrid);
  const icon = this.querySelector("[data-lucide]");
  if (icon) { icon.setAttribute("data-lucide", isGrid ? "grid-2x2" : "list"); lucide.createIcons(); }
});

/* ── Search / Filter ──────────────────────────────── */
document.getElementById("searchInput")?.addEventListener("input", function () {
  const q = this.value.toLowerCase();
  document.querySelectorAll(".file-card").forEach(card => {
    card.style.display = card.dataset.name.includes(q) ? "" : "none";
  });
});

/* ── Drag & Drop Upload ───────────────────────────── */
const dropZone  = document.getElementById("dropZone");
const fileInput = document.getElementById("fileInput");
const form      = document.getElementById("uploadForm");

if (dropZone && fileInput && form) {
  ["dragenter", "dragover"].forEach(e =>
    dropZone.addEventListener(e, ev => { ev.preventDefault(); dropZone.classList.add("drag-over"); })
  );
  ["dragleave", "drop"].forEach(e =>
    dropZone.addEventListener(e, ev => { ev.preventDefault(); dropZone.classList.remove("drag-over"); })
  );

  dropZone.addEventListener("drop", ev => {
    const dt   = ev.dataTransfer;
    const files = dt.files;
    if (!files.length) return;

    // Inject files into existing input and submit
    const input = document.createElement("input");
    input.type  = "file";
    input.name  = "files";
    input.multiple = true;
    // Can't set files directly on file inputs, so use DataTransfer workaround
    const transfer = new DataTransfer();
    Array.from(files).forEach(f => transfer.items.add(f));
    fileInput.files = transfer.files;
    showUploadProgress();
    form.submit();
  });

  dropZone.addEventListener("click", ev => {
    if (ev.target.closest("button")) return;
    fileInput.click();
  });

  fileInput.addEventListener("change", () => {
    if (fileInput.files.length) { showUploadProgress(); form.submit(); }
  });
}

function showUploadProgress() {
  const bar  = document.getElementById("uploadProgressBar");
  const wrap = document.getElementById("uploadProgress");
  if (!bar || !wrap) return;
  wrap.hidden = false;
  let w = 0;
  const iv = setInterval(() => {
    w = Math.min(w + Math.random() * 12, 90);
    bar.style.width = w + "%";
  }, 200);
  // store interval so we don't clean up before navigation
  window._uploadIv = iv;
}

/* ── Toast auto-dismiss ───────────────────────────── */
document.querySelectorAll(".toast").forEach(t => {
  setTimeout(() => t.remove(), 5000);
});

/* ── Storage bar animation ────────────────────────── */
window.addEventListener("load", () => {
  document.querySelectorAll(".storage-bar__fill").forEach(el => {
    const pct = el.dataset.pct || 0;
    el.style.width = "0%";
    setTimeout(() => { el.style.width = pct + "%"; }, 150);
  });
});

/* ── Password visibility toggle ──────────────────── */
function togglePw(btn) {
  const input = btn.closest(".field__input-wrap").querySelector("input");
  const icon  = btn.querySelector("[data-lucide]");
  if (input.type === "password") {
    input.type = "text";
    icon?.setAttribute("data-lucide", "eye-off");
  } else {
    input.type = "password";
    icon?.setAttribute("data-lucide", "eye");
  }
  lucide.createIcons();
}
