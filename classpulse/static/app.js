const palette = ["#6d63f6", "#22b8a7", "#f4a843", "#ea6f91", "#5488e8", "#9d6ad7", "#51b4d2", "#db8b5f", "#84bd6c", "#e36a62"];
const pageNames = {
  overview: "Overview",
  explorer: "Answer explorer",
  leaderboard: "Popularity leaderboard",
  profiles: "Response cards",
  compare: "Class comparisons",
  cleaner: "Smart CSV cleaner"
};
let surveyData = null;
let currentFile = null;
let chartStyle = "doughnut";
let overviewChart = null;
let explorerChart = null;
let comparisonChart = null;

const byId = (id) => document.getElementById(id);
const make = (tag, className, text) => {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
};

function showError(message) {
  const banner = byId("error-banner");
  banner.textContent = message;
  banner.hidden = false;
}

function hideError() {
  byId("error-banner").hidden = true;
}

async function getJson(url, options) {
  const response = await fetch(url, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Something went wrong.");
  return result;
}

function findQuestion(key) {
  return surveyData.questions.find((question) => question.key === key);
}

function fillQuestionSelect(select, selectedKey) {
  select.replaceChildren();
  surveyData.questions.forEach((question) => {
    const option = document.createElement("option");
    option.value = question.key;
    option.textContent = question.label;
    select.append(option);
  });
  if (selectedKey && surveyData.questions.some((question) => question.key === selectedKey)) {
    select.value = selectedKey;
  }
}

function updateStats() {
  const stats = surveyData.stats;
  byId("stat-responses").textContent = stats.total_responses.toLocaleString();
  byId("stat-questions").textContent = stats.question_count.toLocaleString();
  byId("stat-missing").textContent = stats.missing_answers.toLocaleString();
  byId("stat-duplicates").textContent = stats.duplicate_records.toLocaleString();
  byId("cleaner-missing").textContent = stats.missing_answers.toLocaleString();
  byId("cleaner-duplicates").textContent = stats.duplicate_records.toLocaleString();
  byId("profile-count").textContent = `${surveyData.profiles.length} anonymous cards`;

  const summary = byId("summary-stats");
  summary.replaceChildren();
  if (!stats.summary.length) {
    summary.append(make("span", "summary-empty", "No numeric summary questions found."));
  } else {
    stats.summary.forEach((item) => {
      const block = make("div", "summary-value");
      block.append(make("strong", "", item.average.toFixed(1)), make("span", "", `${item.label} · n=${item.count}`));
      summary.append(block);
    });
  }
}

function drawChart(canvasId, currentChart, question, type) {
  if (currentChart) currentChart.destroy();
  const canvas = byId(canvasId);
  const answers = question ? question.answers : [];
  if (!window.Chart || !answers.length) return null;
  const isBar = type === "bar";
  return new Chart(canvas, {
    type: isBar ? "bar" : "doughnut",
    data: {
      labels: answers.map((answer) => answer.label),
      datasets: [{
        data: answers.map((answer) => answer.count),
        backgroundColor: answers.map((_, index) => palette[index % palette.length]),
        borderColor: "#ffffff",
        borderWidth: isBar ? 0 : 3,
        borderRadius: isBar ? 7 : 0,
        hoverOffset: 7,
        maxBarThickness: 38
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: isBar ? "y" : "x",
      cutout: "67%",
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: (context) => {
          const answer = answers[context.dataIndex];
          return ` ${answer.count} responses · ${answer.percentage}%`;
        } } }
      },
      scales: isBar ? {
        x: { beginAtZero: true, grid: { color: "#edf0f7" }, ticks: { precision: 0, color: "#798198" } },
        y: { grid: { display: false }, ticks: { color: "#525a70" } }
      } : {},
      animation: { duration: 450 }
    }
  });
}

function renderLegend(containerId, question) {
  const container = byId(containerId);
  container.replaceChildren();
  (question ? question.answers : []).slice(0, 12).forEach((answer, index) => {
    const item = make("div", "legend-item");
    const dot = make("i", "legend-dot");
    dot.style.backgroundColor = palette[index % palette.length];
    item.append(dot, make("span", "", answer.label), make("b", "", `${answer.count} · ${answer.percentage}%`));
    container.append(item);
  });
}

function renderSpotlight(questionKey) {
  const question = findQuestion(questionKey) || surveyData.questions[0];
  if (!question) return;
  byId("overview-question").value = question.key;
  overviewChart = drawChart("overview-chart", overviewChart, question, chartStyle);
  renderLegend("chart-legend", question);
}

function renderExplorer(questionKey) {
  const question = findQuestion(questionKey) || surveyData.questions[0];
  if (!question) return;
  byId("explorer-question").value = question.key;
  byId("explorer-heading").textContent = question.label;
  byId("answer-count").textContent = `${question.total_answers} answered`;
  explorerChart = drawChart("explorer-chart", explorerChart, question, chartStyle);
  renderLegend("explorer-legend", question);
  const body = byId("answer-table");
  body.replaceChildren();
  question.answers.forEach((answer, index) => {
    const row = make("tr");
    const answerCell = make("td");
    const dot = make("i", "table-dot");
    dot.style.backgroundColor = palette[index % palette.length];
    answerCell.append(dot, document.createTextNode(answer.label));
    row.append(answerCell, make("td", "", answer.count.toLocaleString()), make("td", "", `${answer.percentage}%`));
    body.append(row);
  });
}

function renderInsights() {
  const list = byId("insights-list");
  list.replaceChildren();
  const insights = surveyData.insights.slice(0, 5);
  if (!insights.length) {
    list.append(make("p", "muted-label", "There are not enough answered categories to report insights."));
    return;
  }
  insights.forEach((insight, index) => {
    const item = make("div", "insight-item");
    item.append(make("span", "insight-index", String(index + 1).padStart(2, "0")), make("p", "", insight));
    list.append(item);
  });
}

function renderLeaderboard() {
  const grid = byId("leaderboard-grid");
  grid.replaceChildren();
  surveyData.leaderboards.forEach((board, index) => {
    const card = make("article", "panel leaderboard-card");
    const head = make("div", "leaderboard-head");
    head.append(make("span", "leader-icon", ["☕", "⌘", "🏏", "♫"][index] || "✳"));
    const heading = make("div");
    heading.append(make("p", "eyebrow", "MOST POPULAR"), make("h2", "", board.question));
    head.append(heading);
    const rows = make("div", "ranking-list");
    board.rankings.forEach((answer) => {
      const row = make("div", "ranking-row");
      row.append(make("span", "rank-number", String(answer.rank).padStart(2, "0")));
      const middle = make("div", "rank-main");
      middle.append(make("strong", "", answer.label));
      const track = make("div", "rank-track");
      const fill = make("span", "rank-fill");
      fill.style.width = `${answer.percentage}%`;
      fill.style.backgroundColor = palette[(answer.rank - 1) % palette.length];
      track.append(fill);
      middle.append(track);
      row.append(middle, make("b", "rank-count", `${answer.count} <small>${answer.percentage}%</small>`));
      rows.append(row);
    });
    card.append(head, rows, make("p", "leaderboard-foot", `${board.total_answers} answered · share of valid responses`));
    grid.append(card);
  });
  if (!surveyData.leaderboards.length) grid.append(make("p", "muted-label", "The four headline survey questions were not found in this CSV."));
}

function renderProfiles() {
  const grid = byId("profile-grid");
  grid.replaceChildren();
  surveyData.profiles.forEach((profile, index) => {
    const card = make("article", "profile-card");
    const top = make("div", "profile-card-top");
    top.append(make("span", "avatar", String((index % 9) + 1).padStart(2, "0")), make("div", "", profile.id));
    const badges = make("div", "profile-badges");
    const fields = [
      [profile.favorites["Tea, coffee or neither"], "Beverage", "☕"],
      [profile.favorites["Favourite programming language"], "Language", "⌘"],
      [profile.favorites["Favourite IPL team"], "IPL team", "🏏"],
      [profile.favorites["Favourite singer"], "Singer", "♫"]
    ];
    fields.forEach(([value, label, icon]) => {
      if (!value) return;
      const badge = make("div", "profile-pref");
      badge.append(make("span", "pref-icon", icon), make("div", "", value), make("small", "", label));
      badges.append(badge);
    });
    card.append(top, badges);
    grid.append(card);
  });
}

function fillCompareSelects() {
  const first = byId("compare-first");
  const second = byId("compare-second");
  fillQuestionSelect(first, first.value);
  fillQuestionSelect(second, second.value);
  if (surveyData.questions.length > 1 && first.value === second.value) second.selectedIndex = 1;
}

function renderAll() {
  const overviewKey = byId("overview-question").value;
  const explorerKey = byId("explorer-question").value;
  updateStats();
  fillQuestionSelect(byId("overview-question"), overviewKey || "Tea, coffee or neither");
  fillQuestionSelect(byId("explorer-question"), explorerKey || "Tea, coffee or neither");
  renderSpotlight(byId("overview-question").value);
  renderExplorer(byId("explorer-question").value);
  renderInsights();
  renderLeaderboard();
  renderProfiles();
  fillCompareSelects();
  byId("dataset-label").textContent = currentFile ? currentFile.name : "Class survey.csv";
  byId("cleaner-file-label").textContent = currentFile ? `Reviewing ${currentFile.name}.` : "Reviewing the original class survey.";
  byId("reset-data").hidden = !currentFile;
  byId("download-status").hidden = true;
}

function navigate(page) {
  const pageKey = pageNames[page] ? page : "overview";
  document.querySelectorAll(".page-section").forEach((section) => section.classList.toggle("active", section.id === `page-${pageKey}`));
  document.querySelectorAll(".nav-link").forEach((link) => link.classList.toggle("active", link.dataset.page === pageKey));
  byId("page-title").textContent = pageNames[pageKey];
  if (location.hash !== `#${pageKey}`) history.replaceState(null, "", `#${pageKey}`);
}

async function loadDefault() {
  try {
    surveyData = await getJson("/api/analytics");
    byId("loading").hidden = true;
    byId("app-content").hidden = false;
    renderAll();
    navigate(location.hash.replace("#", "") || "overview");
  } catch (error) {
    byId("loading").hidden = true;
    showError(error.message);
  }
}

byId("overview-question").addEventListener("change", (event) => renderSpotlight(event.target.value));
byId("explorer-question").addEventListener("change", (event) => renderExplorer(event.target.value));
document.querySelectorAll("[data-chart]").forEach((button) => {
  button.addEventListener("click", () => {
    chartStyle = button.dataset.chart;
    document.querySelectorAll("[data-chart]").forEach((peer) => peer.classList.toggle("selected", peer.dataset.chart === chartStyle));
    renderSpotlight(byId("overview-question").value);
    renderExplorer(byId("explorer-question").value);
  });
});
document.querySelectorAll("[data-page]").forEach((link) => link.addEventListener("click", (event) => {
  event.preventDefault();
  navigate(link.dataset.page);
}));
window.addEventListener("hashchange", () => navigate(location.hash.replace("#", "")));

byId("csv-upload").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  event.target.value = "";
  if (!file) return;
  const form = new FormData();
  form.append("file", file);
  hideError();
  try {
    const result = await getJson("/api/analyze", { method: "POST", body: form });
    surveyData = result;
    currentFile = file;
    renderAll();
    navigate("overview");
  } catch (error) {
    showError(error.message);
  }
});

byId("reset-data").addEventListener("click", async () => {
  hideError();
  try {
    const originalSurvey = await getJson("/api/analytics");
    surveyData = originalSurvey;
    currentFile = null;
    renderAll();
    navigate("overview");
  } catch (error) {
    showError(error.message);
  }
});

byId("compare-button").addEventListener("click", async () => {
  const first = byId("compare-first").value;
  const second = byId("compare-second").value;
  hideError();
  try {
    let result;
    if (currentFile) {
      const form = new FormData();
      form.append("first", first);
      form.append("second", second);
      form.append("file", currentFile);
      result = await getJson("/api/compare", { method: "POST", body: form });
    } else {
      result = await getJson(`/api/compare?first=${encodeURIComponent(first)}&second=${encodeURIComponent(second)}`);
    }
    byId("compare-summary").textContent = `${result.total_responses} responses answered both questions.`;
    const body = byId("compare-table");
    body.replaceChildren();
    result.pairs.forEach((pair) => {
      const row = make("tr");
      row.append(make("td", "", `${pair.first} × ${pair.second}`), make("td", "", pair.count.toLocaleString()));
      body.append(row);
    });
    if (comparisonChart) comparisonChart.destroy();
    const chartRows = result.pairs.slice(0, 10);
    if (window.Chart && chartRows.length) {
      comparisonChart = new Chart(byId("compare-chart"), {
        type: "bar",
        data: {
          labels: chartRows.map((pair) => `${pair.first} × ${pair.second}`),
          datasets: [{ data: chartRows.map((pair) => pair.count), backgroundColor: chartRows.map((_, i) => palette[i % palette.length]), borderRadius: 6 }]
        },
        options: { indexAxis: "y", responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, ticks: { precision: 0 } } } }
      });
    }
  } catch (error) {
    showError(error.message);
  }
});

byId("download-cleaned").addEventListener("click", async () => {
  hideError();
  const status = byId("download-status");
  try {
    let response;
    if (currentFile) {
      const form = new FormData();
      form.append("file", currentFile);
      response = await fetch("/api/clean", { method: "POST", body: form });
    } else {
      const originalResponse = await fetch("/api/analytics");
      if (!originalResponse.ok) throw new Error("Could not reload the original survey.");
      const csvResponse = await fetch("/api/clean-original");
      response = csvResponse;
    }
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || "Could not clean this CSV.");
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const anchor = make("a");
    anchor.href = url;
    anchor.download = "classpulse-cleaned.csv";
    anchor.click();
    URL.revokeObjectURL(url);
    status.textContent = `Cleaned copy downloaded. ${response.headers.get("X-Duplicates-Removed") || "0"} exact duplicate rows removed; the original is unchanged.`;
    status.hidden = false;
  } catch (error) {
    showError(error.message);
  }
});

loadDefault();
