(() => {
  const palette = [
    "#168575",
    "#527DB5",
    "#D59A52",
    "#9273B5",
    "#D46F6F",
    "#5A9CAB",
    "#869D57",
    "#B17D9C",
    "#607D8B",
    "#B49B73",
  ];

  const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;

  function readJSON(id) {
    const element = document.getElementById(id);

    return element ? JSON.parse(element.textContent) : null;
  }

  function createEvaluationChart(
    id,
    items,
    key,
    label,
    selectedK,
    color,
    minimum,
    maximum,
  ) {
    const canvas = document.getElementById(id);

    if (!canvas) return;

    const labels = items.map((item) => item.k);

    const values = items.map((item) => item[key]);

    new Chart(canvas, {
      type: "line",

      data: {
        labels: labels,

        datasets: [
          {
            label: label,

            data: values,

            borderColor: color,

            backgroundColor: color + "18",

            borderWidth: 2.5,

            tension: 0,

            fill: true,

            pointRadius: items.map((item) => (item.k === selectedK ? 7 : 4)),

            pointBackgroundColor: items.map((item) =>
              item.k === selectedK ? "#168575" : color,
            ),

            pointBorderColor: "#ffffff",

            pointBorderWidth: 2,

            pointHoverRadius: 8,
          },
        ],
      },

      options: {
        responsive: true,

        maintainAspectRatio: false,

        animation: {
          duration: reducedMotion ? 0 : 700,
        },

        plugins: {
          legend: {
            display: false,
          },

          tooltip: {
            callbacks: {
              title: (items) => {
                return `K = ${items[0].label}`;
              },

              label: (context) => {
                return `${label}: ` + Number(context.parsed.y).toFixed(4);
              },

              afterLabel: (context) => {
                const k = Number(context.label);

                return k === selectedK ? "Selected K" : "";
              },
            },
          },
        },

        scales: {
          x: {
            title: {
              display: true,
              text: "Jumlah Cluster (K)",
            },

            grid: {
              display: false,
            },
          },

          y: {
            min: minimum,

            max: maximum,

            title: {
              display: true,
              text: label,
            },

            grid: {
              color: "#edf0f2",
            },
          },
        },
      },
    });
  }

  /* Elbow Method and Silhouette Score */

  function renderKMeansEvaluation() {
    const data = readJSON("unsupervisedEvaluationData");

    if (!data) return;

    const items = data.evaluations;

    const silhouetteItems = items.filter(
      (item) => item.silhouette_score !== null,
    );

    createEvaluationChart(
      "elbowChart",

      items,

      "inertia",

      "Inertia",

      data.selected_k,

      "#168575",

      0,

      undefined,
    );

    createEvaluationChart(
      "silhouetteChart",

      silhouetteItems,

      "silhouette_score",

      "Silhouette Score",

      data.selected_k,

      "#527DB5",

      Math.min(0, ...silhouetteItems.map((item) => item.silhouette_score)),

      1,
    );
  }

  /* Cluster Churn Comparison */

  function renderClusterChurnComparison() {
    const canvas = document.getElementById("clusterChurnComparisonChart");

    const data = readJSON("clusterAnalysisData");

    if (!canvas || !data) return;

    const overallRate = Number(data.overall_statistics.churn_rate);

    const labels = data.clusters.map((item) => item.name);

    const churnRates = data.clusters.map((item) => item.churn_rate);

    const colors = data.clusters.map(
      (item) => palette[item.cluster % palette.length],
    );

    new Chart(canvas, {
      type: "bar",

      data: {
        labels: labels,

        datasets: [
          {
            type: "bar",

            label: "Cluster Churn Rate",

            data: churnRates,

            backgroundColor: colors,

            borderRadius: 5,

            maxBarThickness: 70,

            order: 2,
          },

          {
            type: "line",

            label: "Overall Churn Rate",

            data: labels.map(() => overallRate),

            borderColor: "#132b34",

            backgroundColor: "#132b34",

            borderDash: [6, 5],

            borderWidth: 2,

            pointRadius: 0,

            pointHoverRadius: 0,

            fill: false,

            tension: 0,

            order: 1,
          },
        ],
      },

      options: {
        responsive: true,

        maintainAspectRatio: false,

        animation: {
          duration: reducedMotion ? 0 : 700,
        },

        interaction: {
          mode: "index",
          intersect: false,
        },

        plugins: {
          legend: {
            position: "bottom",

            labels: {
              usePointStyle: true,
              padding: 18,
            },
          },

          tooltip: {
            callbacks: {
              label: (context) => {
                return (
                  `${context.dataset.label}: ` +
                  `${Number(context.parsed.y).toFixed(2)}%`
                );
              },
            },
          },
        },

        scales: {
          y: {
            beginAtZero: true,

            max: 100,

            title: {
              display: true,
              text: "Churn Rate (%)",
            },

            ticks: {
              callback: (value) => value + "%",
            },

            grid: {
              color: "#edf0f2",
            },
          },

          x: {
            grid: {
              display: false,
            },
          },
        },
      },
    });
  }

  /* Initialize Additional Charts */

  document.addEventListener("DOMContentLoaded", () => {
    if (typeof Chart === "undefined") {
      return;
    }

    const renderers = [renderKMeansEvaluation, renderClusterChurnComparison];

    renderers.forEach((render) => {
      try {
        render();
      } catch (error) {
        console.error(error);

        const message = document.getElementById("chartError");

        if (message) {
          message.textContent = "Visualisasi evaluasi K-Means gagal dimuat.";

          message.hidden = false;
        }
      }
    });
  });
})();
