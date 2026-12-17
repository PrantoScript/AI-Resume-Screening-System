/* Draws the charts and confusion matrix from the REAL metrics saved by train_model.py (METRICS is injected by Flask) */
(function () {
  const labels = METRICS.labels;
  const n = labels.length;

  // ---------- grouped bar chart: precision / recall / F1 per category
  const pc = METRICS.per_class;
  document.getElementById("perClassWrap").style.height = Math.max(320, n * 34) + "px";
  new Chart(document.getElementById("perClassChart"), {
    type: "bar",
    data: {
      labels: labels,
      datasets: [
        { label: "Precision", data: labels.map(l => pc[l].precision), backgroundColor: "#1d5be0", borderRadius: 3 },
        { label: "Recall", data: labels.map(l => pc[l].recall), backgroundColor: "#14a35f", borderRadius: 3 },
        { label: "F1-Score", data: labels.map(l => pc[l].f1), backgroundColor: "#f08c00", borderRadius: 3 },
      ],
    },
    options: {
      indexAxis: "y", maintainAspectRatio: false,
      scales: { x: { min: 0, max: 1 }, y: { ticks: { autoSkip: false, font: { size: 11 } } } },
      plugins: { legend: { position: "top" } },
    },
  });

  // ---------- class distribution
  const dist = METRICS.class_distribution;
  const dl = Object.keys(dist);
  document.getElementById("distWrap").style.height = Math.max(320, dl.length * 26) + "px";
  new Chart(document.getElementById("distChart"), {
    type: "bar",
    data: { labels: dl, datasets: [{ label: "Resumes", data: dl.map(k => dist[k]), backgroundColor: "#6d3fd9", borderRadius: 3 }] },
    options: { indexAxis: "y", maintainAspectRatio: false, plugins: { legend: { display: false } },
               scales: { y: { ticks: { autoSkip: false, font: { size: 11 } } } } },
  });

  // ---------- confusion matrix heatmap (colour = share of that actual class)
  const cm = METRICS.confusion_matrix;
  const table = document.getElementById("cmTable");
  let html = '<thead><tr><th class="cm-corner">Actual \\ Predicted</th>';
  labels.forEach(l => html += "<th>" + l + "</th>");
  html += "</tr></thead><tbody>";
  cm.forEach((row, i) => {
    const total = row.reduce((a, b) => a + b, 0) || 1;
    html += "<tr><th>" + labels[i] + "</th>";
    row.forEach((v, j) => {
      const share = v / total;
      let bg = "#f4f7fd", color = "#c3cde6";
      if (v > 0) {
        if (i === j) { bg = "rgba(29,91,224," + (0.25 + 0.75 * share) + ")"; color = share > 0.5 ? "#fff" : "#0b2a7a"; }
        else { bg = "rgba(229,72,77," + (0.25 + 0.75 * share) + ")"; color = "#fff"; }
      }
      const tip = "Actual: " + labels[i] + " | Predicted: " + labels[j] + " | Count: " + v;
      html += '<td title="' + tip + '" style="background:' + bg + ";color:" + color + '">' + (v || "") + "</td>";
    });
    html += "</tr>";
  });
  table.innerHTML = html + "</tbody>";
})();
