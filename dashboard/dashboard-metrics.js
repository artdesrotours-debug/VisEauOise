(function () {
  "use strict";

  const MASTER_URL = "../data/processed/master_table.csv";
  const PREDICTIONS_URL = "../data/processed/predictions.json";
  const CACHE_KEY = "viseauoise_metrics";
  const CACHE_TTL_MS = 5 * 60 * 1000; // 5 minutes

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) {
      el.textContent = value;
    }
  }

  function formatNumber(value) {
    return new Intl.NumberFormat("fr-FR").format(value);
  }

  function formatPercent(value) {
    return new Intl.NumberFormat("fr-FR", {
      minimumFractionDigits: 1,
      maximumFractionDigits: 1,
    }).format(value);
  }

  function formatDateTime(value) {
    if (!value) return "\u2014";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "\u2014";
    return date.toLocaleDateString("fr-FR", {
      day: "numeric",
      month: "long",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  // --- Cache localStorage ---
  function getCachedMetrics() {
    try {
      const raw = localStorage.getItem(CACHE_KEY);
      if (!raw) return null;
      const cached = JSON.parse(raw);
      if (Date.now() - cached.ts > CACHE_TTL_MS) return null;
      return cached.data;
    } catch (e) {
      return null;
    }
  }

  function setCachedMetrics(data) {
    try {
      localStorage.setItem(
        CACHE_KEY,
        JSON.stringify({ ts: Date.now(), data: data })
      );
    } catch (e) {
      // localStorage indisponible — on continue sans cache
    }
  }

  // --- Chargement donnees ---
  function loadPredictions() {
    return fetch(PREDICTIONS_URL)
      .then(function (response) {
        if (!response.ok) throw new Error("predictions.json introuvable");
        return response.json();
      })
      .catch(function () {
        return null;
      });
  }

  function loadMasterRows() {
    return new Promise(function (resolve) {
      if (!window.Papa) {
        resolve([]);
        return;
      }
      window.Papa.parse(MASTER_URL, {
        download: true,
        header: true,
        skipEmptyLines: true,
        complete: function (results) {
          resolve(results.data || []);
        },
        error: function () {
          resolve([]);
        },
      });
    });
  }

  // --- Calcul metriques ---
  function computeMasterMetrics(rows) {
    if (!rows.length) return null;

    var stations = new Set();
    var params = new Set();
    var dates = [];
    var meteoFilled = 0;

    for (var i = 0; i < rows.length; i++) {
      var row = rows[i];
      var station = String(row.code_station || "").trim();
      var param = String(row.label_param || "").trim();
      var date = String(row.date_prelevement || "").trim().slice(0, 10);

      if (station) stations.add(station);
      if (param) params.add(param);
      if (date) dates.push(date);
      if (String(row.precipitation_mm || "").trim() !== "") meteoFilled++;
    }

    dates.sort();
    var minDate = dates[0] || "";
    var maxDate = dates[dates.length - 1] || "";
    var minYear = minDate ? minDate.slice(0, 4) : "";
    var maxYear = maxDate ? maxDate.slice(0, 4) : "";

    return {
      rowsCount: rows.length,
      stationCount: stations.size,
      paramCount: params.size,
      periodLabel:
        minYear && maxYear
          ? minYear === maxYear
            ? minYear
            : minYear + "\u2013" + maxYear
          : "\u2014",
      meteoCoverage: rows.length ? (meteoFilled / rows.length) * 100 : 0,
    };
  }

  function extractPredictionMetrics(payload) {
    if (!payload) return null;

    var meta = payload.meta || {};
    var stations = payload.stations || {};
    var predictedStations =
      meta.n_stations ||
      Object.values(stations).filter(function (station) {
        return (
          station && station.params && Object.keys(station.params).length > 0
        );
      }).length;

    var models = new Set();
    Object.values(stations).forEach(function (station) {
      Object.values((station && station.params) || {}).forEach(function (
        paramData
      ) {
        Object.keys(paramData.tous_modeles_preds || {}).forEach(function (
          modelName
        ) {
          models.add(modelName);
        });
      });
    });

    return {
      meta: meta,
      predictedStations: predictedStations,
      modelCount: models.size,
    };
  }

  // --- Mise a jour du DOM ---
  function updateIndex(master, predictions) {
    var statValues = Array.from(
      document.querySelectorAll(".stats .stat-value")
    );
    var hasStatIds = document.getElementById("statStations");
    if (!hasStatIds && statValues.length < 5) return;

    var stationValue = master ? formatNumber(master.stationCount) : "\u2014";
    var measureValue = master ? formatNumber(master.rowsCount) : "\u2014";
    var paramValue = master ? formatNumber(master.paramCount) : "\u2014";
    var periodValue = master ? master.periodLabel : "\u2014";
    var modelValue =
      predictions && predictions.modelCount
        ? formatNumber(predictions.modelCount) + " IA"
        : "\u2014";

    if (hasStatIds) {
      setText("statStations", stationValue);
      setText("statMeasures", measureValue);
      setText("statParams", paramValue);
      setText("statPeriod", periodValue);
      setText("statModels", modelValue);
    } else {
      statValues[0].textContent = stationValue;
      statValues[1].textContent = measureValue;
      statValues[2].textContent = paramValue;
      statValues[3].textContent = periodValue;
      statValues[4].textContent = modelValue;
    }

    var footer = document.getElementById("footerMeta");
    if (!footer) return;

    var parts = ["VisEauOise"];
    if (predictions && predictions.meta && predictions.meta.version) {
      parts.push("v" + predictions.meta.version);
    }
    if (predictions && predictions.meta && predictions.meta.run_at) {
      var date = new Date(predictions.meta.run_at);
      if (!Number.isNaN(date.getTime())) {
        parts.push(
          "MAJ " +
            date.toLocaleDateString("fr-FR", {
              day: "numeric",
              month: "short",
              year: "numeric",
            })
        );
      }
    }
    if (predictions && predictions.predictedStations) {
      parts.push(
        formatNumber(predictions.predictedStations) + " stations predites"
      );
    }
    footer.textContent = parts.join(" \u00b7 ");
  }

  function updateMethodology(master, predictions) {
    if (!document.getElementById("metaBanner")) return;

    setText(
      "metaDate",
      predictions ? formatDateTime(predictions.meta.run_at) : "\u2014"
    );
    setText(
      "metaVersion",
      predictions && predictions.meta.version
        ? "v" + predictions.meta.version
        : "\u2014"
    );
    setText(
      "metaStations",
      master && predictions
        ? formatNumber(predictions.predictedStations) +
            " / " +
            formatNumber(master.stationCount)
        : "\u2014"
    );

    if (master) {
      setText(
        "metaMeteo",
        "Integree (" + formatPercent(master.meteoCoverage) + " % des lignes)"
      );
    } else if (predictions && predictions.meta.meteo_ok) {
      setText("metaMeteo", "Integree");
    } else {
      setText("metaMeteo", "Absente");
    }
  }

  // --- Point d'entree ---
  function run() {
    // Essayer le cache d'abord
    var cached = getCachedMetrics();
    if (cached) {
      updateIndex(cached.master, cached.predictions);
      updateMethodology(cached.master, cached.predictions);
    }

    // Charger les donnees en arriere-plan
    Promise.all([loadMasterRows(), loadPredictions()]).then(function (results) {
      var rows = results[0];
      var payload = results[1];
      var master = computeMasterMetrics(rows);
      var predictions = extractPredictionMetrics(payload);

      // Mettre en cache
      setCachedMetrics({ master: master, predictions: predictions });

      updateIndex(master, predictions);
      updateMethodology(master, predictions);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else {
    run();
  }
})();
