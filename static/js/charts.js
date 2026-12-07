const colors = [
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

function readData(id) {
  const element = document.getElementById(id);

  return element ? JSON.parse(element.textContent) : null;
}

function getColor(index) {
  return colors[index % colors.length];
}

function showChartError(message) {
  const element = document.getElementById("chartError");

  if (element) {
    element.textContent = message;
    element.hidden = false;
  }
}

/* Bar Chart */

function createBarChart(id, labels, values, maximum = undefined, suffix = "") {
  const canvas = document.getElementById(id);

  if (!canvas) return;

  new Chart(canvas, {
    type: "bar",

    data: {
      labels: labels,

      datasets: [
        {
          data: values,
          backgroundColor: labels.map((_, index) => getColor(index)),
          borderRadius: 5,
          maxBarThickness: 65,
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
            label: function (context) {
              return context.parsed.y + suffix;
            },
          },
        },
      },

      scales: {
        y: {
          beginAtZero: true,
          max: maximum,

          grid: {
            color: "#edf0f2",
          },

          ticks: {
            callback: function (value) {
              return value + suffix;
            },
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

/* Analytics Dashboard */

function renderAnalytics() {
  const data = readData("analyticsData");

  if (!data) return;

  const labels = data.profiles.map((item) => `Cluster ${item.cluster}`);

  const counts = data.profiles.map((item) => item.customer_count);

  const churnRates = data.profiles.map((item) => item.churn_rate);

  const monthlyCharges = data.profiles.map(
    (item) => item.average_monthly_charges,
  );

  const tenure = data.profiles.map((item) => item.average_tenure);

  const distributionCanvas = document.getElementById("distributionChart");

  if (distributionCanvas) {
    new Chart(distributionCanvas, {
      type: "doughnut",

      data: {
        labels: labels,

        datasets: [
          {
            data: counts,

            backgroundColor: labels.map((_, index) => getColor(index)),

            borderColor: "#ffffff",
            borderWidth: 3,
            hoverOffset: 5,
          },
        ],
      },

      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "65%",

        animation: {
          duration: reducedMotion ? 0 : 750,
        },

        plugins: {
          legend: {
            position: "bottom",

            labels: {
              usePointStyle: true,
              padding: 18,

              font: {
                size: 11,
              },
            },
          },

          tooltip: {
            callbacks: {
              label: function (context) {
                const count = context.raw;

                const percentage = (
                  (count / data.total_customers) *
                  100
                ).toFixed(2);

                return `${count} pelanggan (${percentage}%)`;
              },
            },
          },
        },
      },
    });
  }

  createBarChart("churnChart", labels, churnRates, 100, "%");

  createBarChart("chargesChart", labels, monthlyCharges);

  createBarChart("tenureChart", labels, tenure, undefined, " bulan");
}

/* Model Performance */

function renderPerformance() {
  const data = readData("performanceData");

  if (!data) return;

  const labels = ["Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"];

  const values = [
    data.accuracy,
    data.precision,
    data.recall,
    data.f1_score,
    data.roc_auc,
  ].map((value) => Number((value * 100).toFixed(2)));

  createBarChart("performanceChart", labels, values, 100, "%");
}

/* PCA Scatter Plot */

async function renderScatterPlot() {
  const canvas = document.getElementById("scatterChart");

  if (!canvas) return;

  const status = document.getElementById("scatterStatus");

  try {
    const response = await fetch("/api/cluster-visualization");

    if (!response.ok) {
      throw new Error("Data clustering tidak tersedia.");
    }

    const data = await response.json();

    const newCustomer = readData("newCustomerData");

    const grouped = new Map();

    data.customers.forEach((customer) => {
      const cluster = Number(customer.Cluster);

      if (!grouped.has(cluster)) {
        grouped.set(cluster, []);
      }

      grouped.get(cluster).push({
        x: Number(customer.PC1),
        y: Number(customer.PC2),
      });
    });

    const clusterIds = Array.from(grouped.keys()).sort((a, b) => a - b);

    const datasets = clusterIds.map((cluster) => ({
      label: `Cluster ${cluster}`,

      data: grouped.get(cluster),

      backgroundColor: getColor(cluster) + "66",

      borderColor: getColor(cluster),

      pointRadius: 2.5,
      pointHoverRadius: 5,
      pointBorderWidth: 0,

      order: 3,
    }));

    datasets.push({
      label: "Centroid",

      data: data.centroids.map((item) => ({
        x: Number(item.PC1),
        y: Number(item.PC2),
        cluster: item.Cluster,
      })),

      backgroundColor: "#132b34",
      borderColor: "#132b34",

      pointStyle: "crossRot",
      pointRadius: 9,
      pointHoverRadius: 11,
      pointBorderWidth: 3,

      order: 2,
    });

    if (newCustomer) {
      datasets.push({
        label: `Pelanggan Baru - Cluster ${newCustomer.cluster}`,

        data: [
          {
            x: Number(newCustomer.pc1),
            y: Number(newCustomer.pc2),
          },
        ],

        backgroundColor: "#dc2626",
        borderColor: "#7f1d1d",

        pointStyle: "star",
        pointRadius: 12,
        pointHoverRadius: 15,
        pointBorderWidth: 2,

        order: 1,
      });
    }

    new Chart(canvas, {
      type: "scatter",

      data: {
        datasets: datasets,
      },

      options: {
        responsive: true,
        maintainAspectRatio: false,

        animation: false,

        interaction: {
          mode: "nearest",
          intersect: true,
        },

        plugins: {
          legend: {
            position: "bottom",

            labels: {
              usePointStyle: true,
              padding: 18,

              font: {
                size: 11,
              },
            },
          },

          tooltip: {
            callbacks: {
              label: function (context) {
                const point = context.raw;

                let label = context.dataset.label;

                if (point.cluster !== undefined) {
                  label += ` ${point.cluster}`;
                }

                return (
                  `${label}: ` +
                  `PC1 ${point.x.toFixed(3)}, ` +
                  `PC2 ${point.y.toFixed(3)}`
                );
              },
            },
          },
        },

        scales: {
          x: {
            title: {
              display: true,
              text: "Principal Component 1",
            },

            grid: {
              color: "#edf0f2",
            },
          },

          y: {
            title: {
              display: true,
              text: "Principal Component 2",
            },

            grid: {
              color: "#edf0f2",
            },
          },
        },
      },
    });

    if (status) {
      status.textContent = newCustomer
        ? `${data.customers.length.toLocaleString("id-ID")} pelanggan. ` +
          `Bintang merah menunjukkan posisi pelanggan baru pada Cluster ${newCustomer.cluster}.`
        : `${data.customers.length.toLocaleString("id-ID")} pelanggan ` +
          `dalam ${clusterIds.length} cluster. Klik legenda untuk menampilkan atau menyembunyikan cluster.`;
    }
  } catch (error) {
    console.error(error);

    if (status) {
      status.textContent = "Visualisasi clustering gagal dimuat.";
    }
  }
}

/* Customer Form */

function setupCustomerForm() {
  const internetService = document.getElementById("InternetService");

  if (!internetService) return;

  const relatedFields = [
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
  ];

  function updateInternetFields() {
    const internetValue = internetService.value;

    relatedFields.forEach((name) => {
      const element = document.getElementById(name);

      if (!element) return;

      Array.from(element.options).forEach((option) => {
        option.disabled = false;

        if (internetValue === "No") {
          option.disabled = option.value !== "No internet service";
        } else if (internetValue) {
          option.disabled = option.value === "No internet service";
        }
      });

      if (internetValue === "No") {
        element.value = "No internet service";
      } else if (internetValue && element.value === "No internet service") {
        element.value = "";
      }
    });
  }

  internetService.addEventListener("change", updateInternetFields);

  updateInternetFields();

  const sampleButton = document.getElementById("sampleButton");

  const sample = {
    tenure: 12,
    MonthlyCharges: 85.5,
    TotalCharges: 1026,
    PhoneService: "Yes",
    InternetService: "Fiber optic",
    OnlineSecurity: "No",
    OnlineBackup: "No",
    DeviceProtection: "Yes",
    TechSupport: "No",
    Contract: "Month-to-month",
    PaymentMethod: "Electronic check",
    PaperlessBilling: "Yes",
  };

  if (sampleButton) {
    sampleButton.addEventListener("click", () => {
      Object.entries(sample).forEach(([key, value]) => {
        const element = document.getElementById(key);

        if (element) {
          element.value = value;
        }
      });

      updateInternetFields();
    });
  }
}

/* Initialize Website */

document.addEventListener("DOMContentLoaded", () => {
  setupCustomerForm();

  if (!document.querySelector("canvas")) return;

  if (typeof Chart === "undefined") {
    showChartError("Chart.js gagal dimuat. Periksa koneksi internet.");

    const status = document.getElementById("scatterStatus");

    if (status) {
      status.textContent = "Grafik belum dapat ditampilkan.";
    }

    return;
  }

  Chart.defaults.font.family = '"Segoe UI", Arial, sans-serif';

  Chart.defaults.font.size = 12;

  Chart.defaults.color = "#66747c";

  try {
    renderAnalytics();

    renderPerformance();

    renderScatterPlot();
  } catch (error) {
    console.error(error);

    showChartError("Terjadi kesalahan saat menampilkan visualisasi.");
  }
});
