const canvas = document.querySelector("#network-bg");
const ctx = canvas.getContext("2d");
const pointer = { x: 0, y: 0, active: false };
let particles = [];

function resizeCanvas() {
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.floor(window.innerWidth * ratio);
  canvas.height = Math.floor(window.innerHeight * ratio);
  canvas.style.width = `${window.innerWidth}px`;
  canvas.style.height = `${window.innerHeight}px`;
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  const count = Math.max(42, Math.floor((window.innerWidth * window.innerHeight) / 18000));
  particles = Array.from({ length: count }, () => ({
    x: Math.random() * window.innerWidth,
    y: Math.random() * window.innerHeight,
    vx: (Math.random() - 0.5) * 0.42,
    vy: (Math.random() - 0.5) * 0.42,
    r: 1.2 + Math.random() * 2.4,
  }));
}

function drawNetwork() {
  ctx.clearRect(0, 0, window.innerWidth, window.innerHeight);
  particles.forEach((p) => {
    p.x += p.vx;
    p.y += p.vy;
    if (p.x < 0 || p.x > window.innerWidth) p.vx *= -1;
    if (p.y < 0 || p.y > window.innerHeight) p.vy *= -1;

    if (pointer.active) {
      const dx = pointer.x - p.x;
      const dy = pointer.y - p.y;
      const distance = Math.hypot(dx, dy);
      if (distance < 130) {
        p.x -= dx * 0.002;
        p.y -= dy * 0.002;
      }
    }
  });

  for (let i = 0; i < particles.length; i += 1) {
    for (let j = i + 1; j < particles.length; j += 1) {
      const a = particles[i];
      const b = particles[j];
      const distance = Math.hypot(a.x - b.x, a.y - b.y);
      if (distance < 135) {
        ctx.strokeStyle = `rgba(15, 118, 110, ${0.18 - distance / 900})`;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.stroke();
      }
    }
  }

  particles.forEach((p) => {
    ctx.fillStyle = "rgba(11, 79, 74, 0.36)";
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
    ctx.fill();
  });

  requestAnimationFrame(drawNetwork);
}

function splitList(value) {
  return value
    .split(/,|\n/)
    .map((item) => item.trim())
    .filter(Boolean);
}

function textOrNull(value) {
  const trimmed = value.trim();
  return trimmed ? trimmed : null;
}

function renderChips(items, className = "") {
  if (!items.length) return '<span class="chip">None detected</span>';
  return items.map((item) => `<span class="chip ${className}">${escapeHtml(item)}</span>`).join("");
}

function renderList(items) {
  if (!items.length) return "<p>None.</p>";
  return `<ul class="result-list">${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderResults(data) {
  const evidence = data.evidence
    .map(
      (item) =>
        `<li><a class="evidence-link" href="${escapeHtml(item.url)}" target="_blank" rel="noreferrer">${escapeHtml(item.title)}</a> · ${escapeHtml(item.note)}</li>`
    )
    .join("");

  document.querySelector("#results").className = "";
  document.querySelector("#results").innerHTML = `
    <div class="result-block">
      <h3>Possible Cancer Types</h3>
      <div class="chip-list">${renderChips(data.possible_cancer_types, "type")}</div>
    </div>
    <div class="result-block">
      <h3>Urgent Flags</h3>
      <div class="chip-list">${renderChips(data.urgent_flags, "risk")}</div>
    </div>
    <div class="result-block">
      <h3>Extracted Findings</h3>
      <div class="chip-list">${renderChips(data.extracted_findings)}</div>
    </div>
    <div class="result-block">
      <h3>Next Steps</h3>
      ${renderList(data.suggested_next_steps)}
    </div>
    <div class="result-block">
      <h3>Uploaded Files</h3>
      ${renderList(data.uploaded_files)}
    </div>
    <div class="result-block">
      <h3>Evidence</h3>
      <ul class="result-list">${evidence}</ul>
    </div>
    <div class="result-block">
      <p class="notice">${escapeHtml(data.safety_notice)}</p>
      <p>${escapeHtml(data.uncertainty)}</p>
    </div>
  `;
}

async function analyzeCase(event) {
  event.preventDefault();
  const status = document.querySelector("#status-pill");
  status.textContent = "Analyzing";

  const patientCase = {
    age: Number(document.querySelector("#age").value),
    sex: document.querySelector("#sex").value,
    duration_weeks: document.querySelector("#duration").value ? Number(document.querySelector("#duration").value) : null,
    symptoms: splitList(document.querySelector("#symptoms").value),
    history: splitList(document.querySelector("#history").value),
    imaging_summary: textOrNull(document.querySelector("#imaging").value),
    pathology_summary: textOrNull(document.querySelector("#pathology").value),
    labs: {},
  };

  const formData = new FormData();
  formData.append("patient_case", JSON.stringify(patientCase));
  Array.from(document.querySelector("#files").files).forEach((file) => formData.append("files", file));

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      body: formData,
    });
    if (!response.ok) throw new Error(await response.text());
    renderResults(await response.json());
    status.textContent = "Complete";
  } catch (error) {
    document.querySelector("#results").className = "";
    document.querySelector("#results").innerHTML = `<div class="result-block"><p class="notice">${escapeHtml(error.message)}</p></div>`;
    status.textContent = "Error";
  }
}

document.querySelector("#case-form").addEventListener("submit", analyzeCase);
document.querySelector("#files").addEventListener("change", (event) => {
  const files = Array.from(event.target.files).map((file) => file.name);
  document.querySelector("#file-list").textContent = files.length ? files.join(", ") : "No files selected";
});

window.addEventListener("resize", resizeCanvas);
window.addEventListener("pointermove", (event) => {
  pointer.x = event.clientX;
  pointer.y = event.clientY;
  pointer.active = true;
});
window.addEventListener("pointerleave", () => {
  pointer.active = false;
});

resizeCanvas();
drawNetwork();
