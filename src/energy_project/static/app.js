const form = document.getElementById("asset-form");
const results = document.getElementById("results");

function formatPercent(value) {
  return `${(value * 100).toFixed(1)}%`;
}

function renderResults(payload) {
  results.hidden = false;
  results.innerHTML = `
    <div>
      <h2 class="result-title">Scoring summary</h2>
      <p class="muted">
        The app combines trained models with business rules so the output stays understandable.
      </p>
    </div>
    <div class="result-row">
      <span class="pill">Maintenance failure: <strong>${formatPercent(payload.maintenance_failure_30d)}</strong></span>
      <span class="pill">Next hour energy: <strong>${Number(payload.forecast_next_hour_kwh).toFixed(2)} kWh</strong></span>
      <span class="pill">Quality defect: <strong>${payload.quality_defect_flag}</strong></span>
      <span class="pill">Risk score: <strong>${payload.overall_risk_score}</strong></span>
      <span class="pill">Action: <strong>${payload.action_recommendation}</strong></span>
    </div>
    <p class="muted">Reason codes: ${payload.reason_codes.join(", ")}</p>
  `;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form).entries());

  for (const [key, value] of Object.entries(data)) {
    if (value.trim() !== "" && !Number.isNaN(Number(value))) {
      data[key] = Number(value);
    }
  }

  const response = await fetch("/api/score", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  const payload = await response.json();
  renderResults(payload);
});
