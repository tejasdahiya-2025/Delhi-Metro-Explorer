const API_BASE = "http://127.0.0.1:5000";
const COLORS = { Low: "#22c55e", Medium: "#f59e0b", High: "#ef4444" };
const LABEL_ORDER = ["Low", "Medium", "High"];
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const form = document.getElementById("predict-form");
const selects = {
  Station: document.getElementById("select-station"),
  Line: document.getElementById("select-line"),
  Day_Type: document.getElementById("select-day-type"),
  Season: document.getElementById("select-season"),
  Weather: document.getElementById("select-weather"),
};
const predictBtn = document.getElementById("btn-predict");
const statusMsg = document.getElementById("status-message");
const pill = document.getElementById("connection-pill");
const connectionText = document.getElementById("connection-text");
const priorsBox = document.getElementById("priors");
const resultCard = document.getElementById("result-card");
const resultBadge = document.getElementById("result-badge");
const resultLabel = document.getElementById("result-label");
const probabilitiesBox = document.getElementById("probabilities");

const percent = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 1,
  minimumFractionDigits: 0,
});

function setConnection(state, message) {
  pill.dataset.state = state;
  connectionText.textContent = message;
}

function setStatus(message, tone = "neutral") {
  statusMsg.textContent = message;
  statusMsg.dataset.tone = tone;
}

function setLoading(isLoading) {
  predictBtn.disabled = isLoading;
  predictBtn.classList.toggle("is-loading", isLoading);
  form.setAttribute("aria-busy", String(isLoading));
}

async function fetchJSON(path, options = {}, timeoutMs = 7000) {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      signal: controller.signal,
    });

    if (!response.ok) {
      throw new Error(`Request failed with ${response.status}`);
    }

    return await response.json();
  } finally {
    window.clearTimeout(timeout);
  }
}

function fillSelect(select, values = []) {
  select.replaceChildren();

  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = "Select…";
  placeholder.disabled = true;
  placeholder.selected = true;
  select.append(placeholder);

  values.forEach((value) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value;
    select.append(option);
  });
}

function orderedEntries(source = {}) {
  const rank = (label) => {
    const index = LABEL_ORDER.indexOf(label);
    return index === -1 ? LABEL_ORDER.length : index;
  };

  return Object.entries(source)
    .map(([label, value]) => [label, Number(value)])
    .filter(([, value]) => Number.isFinite(value))
    .sort((a, b) => rank(a[0]) - rank(b[0]));
}

function toPercent(value, maxValue) {
  return maxValue > 1.5 ? value : value * 100;
}

function renderBars(container, source, emptyText) {
  const entries = orderedEntries(source);
  container.replaceChildren();

  if (!entries.length) {
    const empty = document.createElement("p");
    empty.className = "status";
    empty.textContent = emptyText;
    container.append(empty);
    return;
  }

  const maxValue = Math.max(...entries.map(([, value]) => value), 1.5);

  entries.forEach(([label, rawValue]) => {
    const value = Math.max(0, Math.min(100, toPercent(rawValue, maxValue)));
    const row = document.createElement("div");
    row.className = "bar-row";
    row.style.setProperty("--c", COLORS[label] || "#38bdf8");

    const name = document.createElement("span");
    name.className = "bar-label";
    name.textContent = label;

    const track = document.createElement("div");
    track.className = "track";
    track.setAttribute("role", "img");
    track.setAttribute("aria-label", `${label}: ${percent.format(value)} percent`);

    const fill = document.createElement("div");
    fill.className = "fill";
    track.append(fill);

    const number = document.createElement("strong");
    number.className = "bar-value";
    number.textContent = `${percent.format(value)}%`;

    row.append(name, track, number);
    container.append(row);

    requestAnimationFrame(() => {
      fill.style.width = `${Math.max(value, value > 0 ? 3 : 0)}%`;
    });
  });
}

async function loadOptions() {
  setConnection("busy", "Connecting to model…");
  setStatus("Loading stations and model metadata…");
  predictBtn.disabled = true;

  try {
    const data = await fetchJSON("/options");

    fillSelect(selects.Station, data.Station);
    fillSelect(selects.Line, data.Line);
    fillSelect(selects.Day_Type, data.Day_Type);
    fillSelect(selects.Season, data.Season);
    fillSelect(selects.Weather, data.Weather);

    renderBars(priorsBox, data.ClassPriors, "No class priors returned by the API.");

    setConnection("ready", "Model connected");
    setStatus("Ready. Choose a context and predict.");
    predictBtn.disabled = false;
  } catch (error) {
    console.error(error);
    setConnection("error", "Model offline");
    setStatus("Start the local API at 127.0.0.1:5000, then refresh this page.", "error");
    renderBars(priorsBox, {}, "Priors unavailable until the API is reachable.");
  }
}

function renderPrediction(data) {
  const label = String(data.prediction || "").trim();
  const tone = label.toLowerCase();
  const display = label ? `${label} crowd` : "Unknown crowd";

  resultCard.hidden = false;
  resultBadge.textContent = display;
  resultBadge.className = `badge tone-${COLORS[label] ? tone : "unknown"}`;
  resultLabel.textContent = display;
  resultLabel.className = `result-label tone-${COLORS[label] ? tone : "unknown"}`;

  renderBars(probabilitiesBox, data.probabilities, "No confidence values returned by the API.");

  if (!reducedMotion) {
    resultCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  if (!form.reportValidity()) {
    setStatus("Please complete every field before predicting.", "error");
    return;
  }

  const payload = {
    Station: selects.Station.value,
    Line: selects.Line.value,
    Day_Type: selects.Day_Type.value,
    Season: selects.Season.value,
    Weather: selects.Weather.value,
  };

  setLoading(true);
  setConnection("busy", "Predicting…");
  setStatus("Predicting…");

  try {
    const data = await fetchJSON("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    renderPrediction(data);
    setConnection("ready", "Model connected");
    setStatus(`Prediction ready: ${data.prediction} crowd.`, "success");
  } catch (error) {
    console.error(error);
    setConnection("error", "Prediction failed");
    setStatus("Prediction failed. Check the local API and try again.", "error");
  } finally {
    setLoading(false);
  }
});

loadOptions();