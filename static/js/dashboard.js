function chartDefaults() {
  return { responsive: true, plugins: { legend: { position: "bottom" } } };
}

function initDashboardCharts() {
  const dist = document.getElementById("distributionChart");
  if (dist) new Chart(dist, { type: "doughnut", data: { labels: ["Active", "Churned"], datasets: [{ data: JSON.parse(dist.dataset.values), backgroundColor: ["#4058d8", "#ef4444"], borderWidth: 0 }] }, options: chartDefaults() });
  const contract = document.getElementById("contractChart");
  if (contract) {
    const values = JSON.parse(contract.dataset.values);
    new Chart(contract, { type: "bar", data: { labels: Object.keys(values), datasets: [{ label: "Churned", data: Object.values(values).map(v => v.churned), backgroundColor: "#7c5cff", borderRadius: 6 }, { label: "Customers", data: Object.values(values).map(v => v.total), backgroundColor: "#dde3ff", borderRadius: 6 }] }, options: chartDefaults() });
  }
}

function initAnalyticsCharts() {
  const contract = document.getElementById("analyticsContract");
  if (contract) {
    const values = JSON.parse(contract.dataset.values);
    new Chart(contract, { type: "bar", data: { labels: Object.keys(values), datasets: [{ label: "Churn rate (%)", data: Object.values(values).map(v => v.total ? Math.round(v.churned / v.total * 100) : 0), backgroundColor: "#4058d8", borderRadius: 7 }] }, options: chartDefaults() });
  }
  const tenure = document.getElementById("tenureChart");
  if (tenure) {
    const values = JSON.parse(tenure.dataset.values);
    const churn = JSON.parse(tenure.dataset.churn);
    const buckets = ["0-12", "13-24", "25-48", "49-72"];
    const counts = buckets.map(() => 0);
    const churned = buckets.map(() => 0);
    values.forEach((value, i) => {
      const index = value <= 12 ? 0 : value <= 24 ? 1 : value <= 48 ? 2 : 3;
      counts[index]++;
      if (churn[i] === "Yes") churned[index]++;
    });
    new Chart(tenure, { type: "line", data: { labels: buckets, datasets: [{ label: "Churned", data: churned, borderColor: "#ef4444", backgroundColor: "#ffe8e8", fill: true, tension: .35 }, { label: "Total", data: counts, borderColor: "#4058d8", tension: .35 }] }, options: chartDefaults() });
  }
}
