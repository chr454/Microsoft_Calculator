/* main.js — MicroCalc frontend logic */

// ─── Tab Navigation ───────────────────────────────────────────────
document.querySelectorAll(".nav-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    const tab = btn.dataset.tab;
    document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach(p => {
      p.classList.remove("active");
      p.classList.add("hidden");
    });
    btn.classList.add("active");
    const panel = document.getElementById(`tab-${tab}`);
    panel.classList.remove("hidden");
    panel.classList.add("active");
    if (tab === "about") populateAbout();
  });
});

// ─── Magnification hint ───────────────────────────────────────────
const microSel = document.getElementById("microscope_type");
const magHint  = document.getElementById("magHint");

async function loadMicroscopes() {
  const res  = await fetch("/api/microscopes");
  const data = await res.json();
  window._magnifications = data;
  updateMagHint();
}

function updateMagHint() {
  if (!window._magnifications) return;
  const selected = microSel.value;
  const mag = window._magnifications[selected];
  magHint.textContent = mag ? `Magnification: ×${mag.toLocaleString()}` : "Magnification: —";
}

microSel.addEventListener("change", updateMagHint);
loadMicroscopes();

// ─── Image Upload ─────────────────────────────────────────────────
const uploadZone    = document.getElementById("uploadZone");
const imageInput    = document.getElementById("imageInput");
const uploadBtn     = document.getElementById("uploadBtn");
const uploadPlaceholder = document.getElementById("uploadPlaceholder");
const uploadPreview = document.getElementById("uploadPreview");
const previewImg    = document.getElementById("previewImg");
const removeImg     = document.getElementById("removeImg");

uploadBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  imageInput.click();
});
uploadZone.addEventListener("click", (e) => {
  // Don't trigger if the remove button was clicked
  if (e.target.closest(".remove-img")) return;
  // Don't trigger if the file input itself was clicked
  if (e.target === imageInput) return;
  imageInput.click();
});

imageInput.addEventListener("change", () => {
  if (imageInput.files[0]) showPreview(imageInput.files[0]);
});

uploadZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  uploadZone.classList.add("drag-over");
});
uploadZone.addEventListener("dragleave", () => uploadZone.classList.remove("drag-over"));
uploadZone.addEventListener("drop", (e) => {
  e.preventDefault();
  uploadZone.classList.remove("drag-over");
  const file = e.dataTransfer.files[0];
  if (file && file.type.startsWith("image/")) {
    const dt = new DataTransfer();
    dt.items.add(file);
    imageInput.files = dt.files;
    showPreview(file);
  }
});

function showPreview(file) {
  const url = URL.createObjectURL(file);
  previewImg.src = url;
  uploadPlaceholder.classList.add("hidden");
  uploadPreview.classList.remove("hidden");
}

removeImg.addEventListener("click", () => {
  imageInput.value = "";
  previewImg.src = "";
  uploadPlaceholder.classList.remove("hidden");
  uploadPreview.classList.add("hidden");
});

// ─── Calculate Form ───────────────────────────────────────────────
const calcForm   = document.getElementById("calcForm");
const calcBtn    = document.getElementById("calcBtn");
const btnText    = calcBtn.querySelector(".btn-text");
const btnLoader  = calcBtn.querySelector(".btn-loader");

const resultPlaceholder = document.getElementById("resultPlaceholder");
const resultContent     = document.getElementById("resultContent");
const resultError       = document.getElementById("resultError");
const errorList         = document.getElementById("errorList");

calcForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  setLoading(true);
  hideAll();

  const formData = new FormData(calcForm);

  try {
    const res  = await fetch("/api/calculate", { method: "POST", body: formData });
    const data = await res.json();

    if (data.success) {
      showResult(data);
    } else {
      showErrors(data.errors || ["An unknown error occurred."]);
    }
  } catch (err) {
    showErrors(["Network error. Please try again."]);
  } finally {
    setLoading(false);
  }
});

function setLoading(on) {
  calcBtn.disabled = on;
  btnText.classList.toggle("hidden", on);
  btnLoader.classList.toggle("hidden", !on);
}

function hideAll() {
  resultPlaceholder.classList.add("hidden");
  resultContent.classList.add("hidden");
  resultError.classList.add("hidden");
}

function showResult(d) {
  document.getElementById("resValue").textContent    = formatNum(d.real_size);
  document.getElementById("resUnit").textContent     = d.unit;
  document.getElementById("resUser").textContent     = d.username;
  document.getElementById("resMicro").textContent    = d.microscope.split("(")[0].trim();
  document.getElementById("resMag").textContent      = `×${d.magnification.toLocaleString()}`;
  document.getElementById("resMeasured").textContent = `${d.measured_size} mm`;
  document.getElementById("resFormula").textContent  = d.formula;

  const imgWrap  = document.getElementById("resultImageWrap");
  const resultImage = document.getElementById("resultImage");
  if (d.image_url) {
    resultImage.src = d.image_url;
    imgWrap.classList.remove("hidden");
  } else {
    imgWrap.classList.add("hidden");
  }

  resultContent.classList.remove("hidden");
}

function showErrors(errors) {
  errorList.innerHTML = errors.map(e => `<li>${e}</li>`).join("");
  resultError.classList.remove("hidden");
}

function formatNum(n) {
  if (n === null || n === undefined) return "—";
  if (Math.abs(n) >= 1e6 || (Math.abs(n) < 0.001 && n !== 0))
    return n.toExponential(4);
  return parseFloat(n.toPrecision(6)).toString();
}

// ─── History ─────────────────────────────────────────────────────
const historyBody  = document.getElementById("historyBody");
const filterUser   = document.getElementById("filterUser");
const loadHistoryBtn = document.getElementById("loadHistoryBtn");
const loadAllBtn   = document.getElementById("loadAllBtn");

loadHistoryBtn.addEventListener("click", () => loadHistory(filterUser.value.trim()));
loadAllBtn.addEventListener("click", () => {
  filterUser.value = "";
  loadHistory("");
});

async function loadHistory(username = "") {
  const url = username ? `/api/history?username=${encodeURIComponent(username)}` : "/api/history";
  try {
    const res  = await fetch(url);
    const data = await res.json();
    renderHistory(data.records || []);
  } catch {
    historyBody.innerHTML = `<tr><td colspan="9" class="empty-row">Failed to load history.</td></tr>`;
  }
}

function renderHistory(records) {
  if (!records.length) {
    historyBody.innerHTML = `<tr><td colspan="9" class="empty-row">No records found.</td></tr>`;
    return;
  }
  historyBody.innerHTML = records.map(r => `
    <tr>
      <td>${r.id}</td>
      <td>${esc(r.username)}</td>
      <td title="${esc(r.microscope_type)}">${esc(r.microscope_type.split("(")[0].trim())}</td>
      <td>×${r.magnification.toLocaleString()}</td>
      <td>${r.measured_size}</td>
      <td>${formatNum(r.real_size)}</td>
      <td>${esc(r.unit)}</td>
      <td>${esc(r.timestamp)}</td>
      <td><button class="btn-delete" data-id="${r.id}">Delete</button></td>
    </tr>
  `).join("");

  historyBody.querySelectorAll(".btn-delete").forEach(btn => {
    btn.addEventListener("click", async () => {
      if (!confirm("Delete this record?")) return;
      const id  = btn.dataset.id;
      const res = await fetch(`/api/delete/${id}`, { method: "DELETE" });
      const d   = await res.json();
      if (d.success) btn.closest("tr").remove();
    });
  });
}

function esc(str) {
  return String(str)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// ─── About — Microscope Grid ──────────────────────────────────────
async function populateAbout() {
  const grid = document.getElementById("microGrid");
  if (grid.children.length > 0) return;  // already populated
  if (!window._magnifications) return;
  grid.innerHTML = Object.entries(window._magnifications).map(([name, mag]) => `
    <div class="micro-item">
      <span>${name}</span>
      <span class="micro-mag">×${mag.toLocaleString()}</span>
    </div>
  `).join("");
}
