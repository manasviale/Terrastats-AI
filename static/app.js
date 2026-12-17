const form = document.getElementById("query-form");
const input = document.getElementById("question-input");
const submitBtn = document.getElementById("submit-btn");
const loadingBox = document.getElementById("loading-box");
const messageBox = document.getElementById("message-box");
const resultsSection = document.getElementById("results-section");
const metaBar = document.getElementById("meta-bar");
const heroKpiCard = document.getElementById("hero-kpi-card");
const chartsGrid = document.getElementById("charts-grid");
const tableHead = document.getElementById("table-head");
const tableBody = document.getElementById("table-body");
const rowCount = document.getElementById("row-count");
const tableSearch = document.getElementById("table-search");
const exportCsvBtn = document.getElementById("export-csv-btn");
const btnHorizontal = document.getElementById("btn-horizontal");
const btnVertical = document.getElementById("btn-vertical");
const quickLangBtn = document.getElementById("quick-lang-btn");
const quickPopBtn = document.getElementById("quick-pop-btn");
const languageSelect = document.getElementById("language-select");

let barChartInstance = null;
let doughnutChartInstance = null;
let currentPayload = null;
let currentBarOrientation = "y"; // 'y' = horizontal bar, 'x' = vertical column
let currentMessageState = null;
const queryHistory = [];

const t = (key, opts) => (window.TerraStatsI18n ? window.TerraStatsI18n.t(key, opts) : key);
const localizeEntity = (val, category) =>
  window.TerraStatsI18n && window.TerraStatsI18n.localizeEntity
    ? window.TerraStatsI18n.localizeEntity(val, category)
    : val;

const BACKEND_MESSAGE_KEY_MAP = {
  "Please enter a question": "messages.emptyQuestion",
  "Please request between 1 and 50 results": "messages.limitRange",
  "I can help you explore country populations and Indian language statistics. Try asking about a country, population ranking, Indian language, or state.": "messages.unknownTopic",
  "Would you like to see the most populated countries, least populated countries, or the population of a specific country?": "messages.clarifyCountries",
  "Would you like to explore India's most spoken languages or languages spoken in a particular state?": "messages.clarifyLanguages",
};

function resolveBackendMessage(rawMessage, fallbackKey = null) {
  const mappedKey = BACKEND_MESSAGE_KEY_MAP[rawMessage] || fallbackKey;
  if (mappedKey) {
    return { text: t(mappedKey), key: mappedKey };
  }
  return { text: rawMessage, key: null };
}

const exactFormatter = new Intl.NumberFormat("en-IN");
const compactFormatter = new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 2 });

const PALETTE = [
  "#22d3ee", "#818cf8", "#34d399", "#fbbf24", "#f472b6",
  "#38bdf8", "#a78bfa", "#4ade80", "#fb923c", "#e879f9",
  "#2dd4bf", "#60a5fa"
];

// Initialize Lucide icons
lucide.createIcons();

function showMessage(text, type = "info", messageKey = null) {
  currentMessageState = { text, type, messageKey };
  messageBox.className = "rounded-2xl p-4 border text-sm flex items-center gap-3";
  if (type === "error") {
    messageBox.classList.add("bg-rose-950/60", "border-rose-700/80", "text-rose-200");
    messageBox.innerHTML = `<i data-lucide="alert-circle" class="w-5 h-5 text-rose-400 shrink-0"></i><span>${escapeHtml(text)}</span>`;
  } else {
    messageBox.classList.add("glass-card", "border-cyan-500/30", "text-slate-200");
    messageBox.innerHTML = `<i data-lucide="info" class="w-5 h-5 text-cyan-400 shrink-0"></i><span>${escapeHtml(text)}</span>`;
  }
  messageBox.classList.remove("hidden");
  lucide.createIcons();
}

function showClarification(message) {
  resultsSection.classList.add("hidden");

  const resolved = resolveBackendMessage(message);
  showMessage(resolved.text, "info", resolved.key);

  // Keep the question input ready for the user's response
  input.focus();
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function addToHistory(question) {
  if (!question || queryHistory.includes(question)) return;
  queryHistory.unshift(question);
  if (queryHistory.length > 4) queryHistory.pop();

  const bar = document.getElementById("history-bar");
  const container = document.getElementById("history-chips");
  bar.classList.remove("hidden");
  container.innerHTML = "";

  queryHistory.forEach((q) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "px-2.5 py-1 rounded-md bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 truncate max-w-[180px] transition cursor-pointer";
    btn.textContent = q;
    btn.title = q;
    btn.addEventListener("click", () => {
      input.value = q;
      submitQuestion(q);
    });
    container.appendChild(btn);
  });
}

function addMetaPill(iconName, label, value) {
  if (!value) return;
  const span = document.createElement("span");
  span.className = "inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-900/90 border border-slate-800 text-slate-300";
  span.innerHTML = `<i data-lucide="${iconName}" class="w-3.5 h-3.5 text-cyan-400"></i><span class="text-slate-400">${escapeHtml(label)}:</span><strong class="text-white font-medium">${escapeHtml(String(value))}</strong>`;
  metaBar.appendChild(span);
}

function updateKpiStrip(payload, rows, isPopulation) {
  const values = rows.map((r) => (isPopulation ? r.population : r.speakers));
  const total = values.reduce((acc, v) => acc + v, 0);
  const avg = values.length ? Math.round(total / values.length) : 0;
  const topRow = rows[0];
  const entityCategory = isPopulation ? "countries" : "languages";
  const topLabel = localizeEntity(isPopulation ? topRow.country : topRow.language, entityCategory);
  const topVal = isPopulation ? topRow.population : topRow.speakers;

  document.getElementById("kpi-1-label").textContent = t(
    isPopulation ? "kpi.combinedPopulation" : "kpi.combinedSpeakers"
  );
  document.getElementById("kpi-1-value").textContent = compactFormatter.format(total);
  document.getElementById("kpi-1-sub").textContent = t("kpi.totalSuffix", {
    value: exactFormatter.format(total),
  });

  document.getElementById("kpi-2-label").textContent = t(
    isPopulation ? "kpi.mostPopulated" : "kpi.topLanguage"
  );
  document.getElementById("kpi-2-value").textContent = topLabel;
  document.getElementById("kpi-2-sub").textContent = exactFormatter.format(topVal);

  document.getElementById("kpi-3-label").textContent = t("kpi.cohortAverage");
  document.getElementById("kpi-3-value").textContent = compactFormatter.format(avg);
  document.getElementById("kpi-3-sub").textContent = t("kpi.perEntrySuffix", {
    value: exactFormatter.format(avg),
  });

  document.getElementById("kpi-4-value").textContent = t(
    isPopulation ? "kpi.worldBank2025" : "kpi.census2011"
  );
  document.getElementById("kpi-4-sub").textContent = t("kpi.recordsRetrieved", {
    count: rows.length,
  });
}

function renderBarChart(rows, isPopulation, areaLabel) {
  if (barChartInstance) {
    barChartInstance.destroy();
  }

  const entityCategory = isPopulation ? "countries" : "languages";
  const labels = rows.map((r) => localizeEntity(isPopulation ? r.country : r.language, entityCategory));
  const values = rows.map((r) => (isPopulation ? r.population : r.speakers));
  const localizedArea = localizeEntity(areaLabel, "areas");

  document.getElementById("bar-chart-title").textContent = isPopulation
    ? t("charts.topCountriesTitle", { count: rows.length })
    : t("charts.topLanguagesTitle", { count: rows.length, area: localizedArea });
  document.getElementById("bar-chart-subtitle").textContent = t(
    isPopulation ? "charts.worldBankSubtitle" : "charts.censusSubtitle"
  );

  const ctx = document.getElementById("bar-chart").getContext("2d");
  const gradient = ctx.createLinearGradient(0, 0, currentBarOrientation === "y" ? 500 : 0, currentBarOrientation === "x" ? 350 : 0);
  gradient.addColorStop(0, "rgba(34, 211, 238, 0.85)");
  gradient.addColorStop(1, "rgba(99, 102, 241, 0.85)");

  const isHorizontal = currentBarOrientation === "y";

  barChartInstance = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: t(isPopulation ? "charts.populationLabel" : "charts.speakersLabel"),
          data: values,
          backgroundColor: gradient,
          borderColor: "#22d3ee",
          borderWidth: 1,
          borderRadius: 6,
          maxBarThickness: 36,
        },
      ],
    },
    options: {
      indexAxis: currentBarOrientation,
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 450 },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "#0f172a",
          titleColor: "#f8fafc",
          bodyColor: "#22d3ee",
          borderColor: "#334155",
          borderWidth: 1,
          padding: 10,
          callbacks: {
            label: (ctxItem) => ` ${exactFormatter.format(ctxItem.raw)}`,
          },
        },
      },
      scales: {
        x: {
          ticks: {
            color: "#94a3b8",
            font: { family: "JetBrains Mono", size: 11 },
            callback: (val) => (isHorizontal ? compactFormatter.format(val) : labels[val]),
          },
          grid: { color: isHorizontal ? "rgba(148, 163, 184, 0.08)" : "transparent" },
        },
        y: {
          ticks: {
            color: "#e2e8f0",
            font: { family: isHorizontal ? "Inter" : "JetBrains Mono", size: 11 },
            callback: (val) => (isHorizontal ? labels[val] : compactFormatter.format(val)),
          },
          grid: { color: isHorizontal ? "transparent" : "rgba(148, 163, 184, 0.08)" },
        },
      },
    },
  });
}

function renderDoughnutChart(rows, isPopulation) {
  if (doughnutChartInstance) {
    doughnutChartInstance.destroy();
  }

  const entityCategory = isPopulation ? "countries" : "languages";
  const labels = rows.map((r) => localizeEntity(isPopulation ? r.country : r.language, entityCategory));
  const values = rows.map((r) => (isPopulation ? r.population : r.speakers));
  const total = values.reduce((a, b) => a + b, 0);

  const ctx = document.getElementById("doughnut-chart").getContext("2d");
  doughnutChartInstance = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels,
      datasets: [
        {
          data: values,
          backgroundColor: rows.map((_, i) => PALETTE[i % PALETTE.length]),
          borderColor: "#0f172a",
          borderWidth: 2,
          hoverOffset: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "64%",
      plugins: {
        legend: {
          position: "right",
          labels: {
            color: "#cbd5e1",
            boxWidth: 10,
            boxHeight: 10,
            usePointStyle: true,
            pointStyle: "circle",
            font: { family: "Inter", size: 11 },
          },
        },
        tooltip: {
          backgroundColor: "#0f172a",
          titleColor: "#f8fafc",
          bodyColor: "#e2e8f0",
          borderColor: "#334155",
          borderWidth: 1,
          padding: 10,
          callbacks: {
            label: (ctxItem) => {
              const pct = total > 0 ? ((ctxItem.raw / total) * 100).toFixed(1) : 0;
              return ` ${exactFormatter.format(ctxItem.raw)} (${pct}%)`;
            },
          },
        },
      },
    },
  });
}

function renderTable(rows, isPopulation, areaLabel, filterText = "") {
  tableHead.innerHTML = "";
  tableBody.innerHTML = "";

  const totalVolume = rows.reduce((sum, r) => sum + (isPopulation ? r.population : r.speakers), 0);
  const query = filterText.trim().toLowerCase();

  const entityCategory = isPopulation ? "countries" : "languages";
  const filtered = rows
    .map((r, idx) => ({ ...r, originalRank: idx + 1 }))
    .filter((r) => {
      if (!query) return true;
      const rawName = (isPopulation ? r.country : r.language).toLowerCase();
      const localizedName = localizeEntity(
        isPopulation ? r.country : r.language,
        entityCategory
      ).toLowerCase();
      return rawName.includes(query) || localizedName.includes(query);
    });

  rowCount.textContent = t("table.rowCount", {
    filtered: filtered.length,
    total: rows.length,
  });

  const headers = isPopulation
    ? [
        t("table.headers.rank"),
        t("table.headers.country"),
        t("table.headers.population2025"),
        t("table.headers.cohortShare"),
      ]
    : [
        t("table.headers.rank"),
        t("table.headers.language"),
        t("table.headers.speakers2011"),
        t("table.headers.cohortShare"),
      ];

  const headRow = document.createElement("tr");
  headers.forEach((h) => {
    const th = document.createElement("th");
    th.className = "px-5 py-3.5 font-semibold";
    th.textContent = h;
    headRow.appendChild(th);
  });
  tableHead.appendChild(headRow);

  filtered.forEach((row) => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-800/40 transition";

    const rawName = isPopulation ? row.country : row.language;
    const name = localizeEntity(rawName, entityCategory);
    const metric = isPopulation ? row.population : row.speakers;
    const sharePct = totalVolume > 0 ? ((metric / totalVolume) * 100).toFixed(1) : "0.0";

    tr.innerHTML = `
      <td class="px-5 py-3.5 font-mono text-xs text-slate-400">#${row.originalRank}</td>
      <td class="px-5 py-3.5 font-medium text-white">${escapeHtml(name)}</td>
      <td class="px-5 py-3.5 font-mono text-cyan-300">${exactFormatter.format(metric)}</td>
      <td class="px-5 py-3.5 w-48">
        <div class="flex items-center gap-2.5">
          <div class="flex-1 h-2 rounded-full bg-slate-800 overflow-hidden">
            <div class="h-full rounded-full bg-gradient-to-r from-cyan-400 to-indigo-400" style="width: ${Math.min(100, Number(sharePct))}%"></div>
          </div>
          <span class="text-xs font-mono text-slate-300 w-11 text-right">${sharePct}%</span>
        </div>
      </td>
    `;
    tableBody.appendChild(tr);
  });
}

function renderDashboard(payload, { preserveFilter = false } = {}) {
  currentPayload = payload;
  if (!preserveFilter) {
    tableSearch.value = "";
  }
  currentMessageState = null;
  messageBox.classList.add("hidden");
  resultsSection.classList.remove("hidden");
  metaBar.innerHTML = "";
  heroKpiCard.classList.add("hidden");
  chartsGrid.classList.add("hidden");

  const rows = payload.data || [];
  if (rows.length === 0) {
    resultsSection.classList.add("hidden");
    showMessage(t("messages.noRecords"), "info", "messages.noRecords");
    return;
  }

  // Determine category even when called from direct /languages/top or /population/top endpoints
  const isPopulation = payload.category === "population" || ("country" in rows[0]);
  const areaLabel = payload.area || "India";
  const localizedArea = localizeEntity(areaLabel, "areas");
  const entityCategory = isPopulation ? "countries" : "languages";

  addMetaPill(
    "layers",
    t("meta.domain"),
    t(isPopulation ? "meta.domainPopulation" : "meta.domainLanguages")
  );
  if (!isPopulation) addMetaPill("map-pin", t("meta.region"), localizedArea);
  if (payload.entity) {
    addMetaPill("target", t("meta.extractedEntity"), localizeEntity(payload.entity, entityCategory));
  }
  addMetaPill("calendar", t("meta.year"), payload.year || (isPopulation ? 2025 : 2011));
  lucide.createIcons();

  updateKpiStrip(payload, rows, isPopulation);

  if (rows.length === 1) {
    const item = rows[0];
    heroKpiCard.classList.remove("hidden");
    document.getElementById("hero-title").textContent = isPopulation
      ? t("hero.nationalPopulationTitle", { country: localizeEntity(item.country, "countries") })
      : t("hero.totalSpeakersTitle", {
          language: localizeEntity(item.language, "languages"),
          area: localizedArea,
        });
    document.getElementById("hero-subtitle").textContent = isPopulation
      ? t("hero.worldBankSubtitle", { year: item.year })
      : t("hero.censusSubtitle", { year: payload.year || 2011 });
    document.getElementById("hero-metric").textContent = exactFormatter.format(
      isPopulation ? item.population : item.speakers
    );
  } else {
    chartsGrid.classList.remove("hidden");
    renderBarChart(rows, isPopulation, areaLabel);
    renderDoughnutChart(rows, isPopulation);
  }

  renderTable(rows, isPopulation, areaLabel, tableSearch.value);
}

async function submitQuestion(question) {
  const trimmed = question.trim();
  if (!trimmed) return;

  messageBox.classList.add("hidden");
  resultsSection.classList.add("hidden");
  loadingBox.classList.remove("hidden");
  submitBtn.disabled = true;

  try {
    const activeLang = window.TerraStatsI18n ? window.TerraStatsI18n.getLanguage() : "en";
    const response = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: trimmed, language: activeLang }),
    });

    const data = await response.json();

    if (!response.ok) {
      const resolvedErr = resolveBackendMessage(data.detail || "", "messages.requestFailed");
      showMessage(resolvedErr.text || t("messages.requestFailed"), "error", resolvedErr.key);
      return;
    }

    addToHistory(trimmed);

    // Handle clarification requests
    if (data.needs_clarification) {
      showClarification(data.message);
      return;
    }

    // Handle unsupported questions
    if (data.category === "unknown") {
      const resolvedUnknown = resolveBackendMessage(data.message);
      showMessage(resolvedUnknown.text, "info", resolvedUnknown.key);
      return;
    }

    // Display analytics results
    renderDashboard(data);
  } catch {
    showMessage(t("messages.serverUnreachable"), "error", "messages.serverUnreachable");
  } finally {
    loadingBox.classList.add("hidden");
    submitBtn.disabled = false;
  }
}

async function loadQuickDataset(type) {
  const isPop = type === "population";
  const endpoint = isPop ? "/population/top?limit=8" : "/languages/top?limit=8";

  quickLangBtn.className = isPop
    ? "px-3 py-1.5 rounded-md text-xs font-medium transition flex items-center gap-1.5 text-slate-400 hover:text-white"
    : "px-3 py-1.5 rounded-md text-xs font-medium transition flex items-center gap-1.5 bg-slate-800 text-cyan-300";

  quickPopBtn.className = isPop
    ? "px-3 py-1.5 rounded-md text-xs font-medium transition flex items-center gap-1.5 bg-slate-800 text-cyan-300"
    : "px-3 py-1.5 rounded-md text-xs font-medium transition flex items-center gap-1.5 text-slate-400 hover:text-white";

  try {
    const res = await fetch(endpoint);
    if (!res.ok) return;
    const data = await res.json();
    renderDashboard(data);
  } catch {
    // Ignore initial dataset fetch errors
  }
}

// Event Listeners
form.addEventListener("submit", (e) => {
  e.preventDefault();
  submitQuestion(input.value);
});

document.querySelectorAll(".sample-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const q = btn.getAttribute("data-query") || btn.textContent.trim();
    input.value = q;
    submitQuestion(q);
  });
});

if (languageSelect) {
  languageSelect.addEventListener("change", async (e) => {
    if (!window.TerraStatsI18n) return;
    await window.TerraStatsI18n.changeLanguage(e.target.value);
    if (currentPayload && !resultsSection.classList.contains("hidden")) {
      renderDashboard(currentPayload, { preserveFilter: true });
    } else if (currentMessageState?.messageKey && !messageBox.classList.contains("hidden")) {
      showMessage(
        t(currentMessageState.messageKey),
        currentMessageState.type,
        currentMessageState.messageKey
      );
    }
  });
}

quickLangBtn.addEventListener("click", () => loadQuickDataset("language"));
quickPopBtn.addEventListener("click", () => loadQuickDataset("population"));

btnHorizontal.addEventListener("click", () => {
  if (currentBarOrientation === "y" || !currentPayload) return;
  currentBarOrientation = "y";
  btnHorizontal.className = "px-2.5 py-1 rounded-md font-medium bg-cyan-500/20 text-cyan-300 transition";
  btnVertical.className = "px-2.5 py-1 rounded-md font-medium text-slate-400 hover:text-white transition";
  const rows = currentPayload.data || [];
  const isPop = currentPayload.category === "population" || ("country" in rows[0]);
  renderBarChart(rows, isPop, currentPayload.area || "India");
});

btnVertical.addEventListener("click", () => {
  if (currentBarOrientation === "x" || !currentPayload) return;
  currentBarOrientation = "x";
  btnVertical.className = "px-2.5 py-1 rounded-md font-medium bg-cyan-500/20 text-cyan-300 transition";
  btnHorizontal.className = "px-2.5 py-1 rounded-md font-medium text-slate-400 hover:text-white transition";
  const rows = currentPayload.data || [];
  const isPop = currentPayload.category === "population" || ("country" in rows[0]);
  renderBarChart(rows, isPop, currentPayload.area || "India");
});

tableSearch.addEventListener("input", (e) => {
  if (!currentPayload) return;
  const rows = currentPayload.data || [];
  const isPop = currentPayload.category === "population" || ("country" in rows[0]);
  renderTable(rows, isPop, currentPayload.area || "India", e.target.value);
});

exportCsvBtn.addEventListener("click", () => {
  if (!currentPayload || !currentPayload.data || !currentPayload.data.length) return;
  const rows = currentPayload.data;
  const isPop = currentPayload.category === "population" || ("country" in rows[0]);
  const headers = isPop ? ["Rank", "Country", "Population", "Year"] : ["Rank", "Language", "Speakers", "Area"];
  const lines = [
    headers.join(","),
    ...rows.map((r, i) =>
      isPop
        ? `${i + 1},"${r.country}",${r.population},${r.year}`
        : `${i + 1},"${r.language}",${r.speakers},"${currentPayload.area || "India"}"`
    ),
  ];

  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = isPop ? "population_analytics.csv" : "language_analytics.csv";
  link.click();
  URL.revokeObjectURL(url);
});

// Boot sequence
async function boot() {
  if (window.TerraStatsI18n) {
    const activeLang = await window.TerraStatsI18n.init();
    if (languageSelect) {
      languageSelect.value = activeLang;
    }
  }
  await loadQuickDataset("language");
}

boot();