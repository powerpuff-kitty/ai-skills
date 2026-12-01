/* Synthetic working data and pure state transformations. No renderer dependency. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.ChartExampleModel = api;
})(typeof globalThis === "object" ? globalThis : this, function () {
  "use strict";

  const records = Object.freeze([
    { month: "2026-01", label: "January 2026", value: 120 },
    { month: "2026-02", label: "February 2026", value: null },
    { month: "2026-03", label: "March 2026", value: 90 },
    { month: "2026-04", label: "April 2026", value: -10 },
    { month: "2026-05", label: "May 2026", value: 200 },
    { month: "2026-06", label: "June 2026", value: 0 },
  ].map(Object.freeze));
  const periods = Object.freeze({
    all: { label: "All supplied months", start: "2026-01", end: "2026-12" },
    q1: { label: "Q1 2026", start: "2026-01", end: "2026-03" },
    q2: { label: "Q2 2026", start: "2026-04", end: "2026-06" },
    q3: { label: "Q3 2026", start: "2026-07", end: "2026-09" },
  });

  function validateRows(rows) {
    const keys = new Set();
    for (const row of rows) {
      if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(row.month) || keys.has(row.month)) {
        throw new TypeError("Each row needs a unique YYYY-MM key.");
      }
      if (typeof row.label !== "string" ||
          (row.value !== null && (typeof row.value !== "number" || !Number.isFinite(row.value)))) {
        throw new TypeError("Labels must be strings; values must be finite numbers or null.");
      }
      keys.add(row.month);
    }
  }

  function visibleRows(rows, state) {
    if (!Object.hasOwn(periods, state.period)) throw new RangeError("Unknown period filter.");
    const period = periods[state.period];
    return rows.filter(row => row.month >= period.start && row.month <= period.end &&
      (!state.lossesOnly || (row.value !== null && row.value < 0)))
      .sort((a, b) => a.month.localeCompare(b.month));
  }

  function normalize(rows, state) {
    const visible = visibleRows(rows, state);
    const selected = visible.find(row => row.month === state.selected);
    return { ...state, selected: selected ? selected.month : visible[0]?.month ?? null };
  }

  function initialState(rows = records) {
    validateRows(rows);
    return normalize(rows, { period: "all", lossesOnly: false, selected: null });
  }

  function reduce(rows, state, action) {
    switch (action.type) {
      case "period": return normalize(rows, { ...state, period: action.value });
      case "losses": return normalize(rows, { ...state, lossesOnly: Boolean(action.value) });
      case "select": return normalize(rows, { ...state, selected: action.value });
      case "hover": {
        // A focused mark owns inspection until explicit activation or focus moves.
        // This keeps details and roving selection stable when rendering restores focus.
        const focusVisible = visibleRows(rows, state).some(row => row.month === action.focusedMonth);
        return normalize(rows, { ...state, selected: focusVisible ? action.focusedMonth : action.value });
      }
      case "reset": return initialState(rows);
      default: throw new RangeError("Unknown chart action.");
    }
  }

  function derive(rows, state) {
    const current = normalize(rows, state);
    const visible = visibleRows(rows, current);
    const known = visible.filter(row => row.value !== null);
    const subtotal = known.length ? known.reduce((sum, row) => sum + row.value, 0) : null;
    return {
      state: current,
      rows: visible,
      selected: visible.find(row => row.month === current.selected) ?? null,
      count: visible.length,
      knownCount: known.length,
      missingCount: visible.length - known.length,
      subtotal,
      total: visible.length && known.length === visible.length ? subtotal : null,
      periodLabel: periods[current.period].label,
      filterLabel: current.lossesOnly ? "Negative months only" : "All supplied values",
    };
  }

  function csv(view) {
    // Text fields are escaped for CSV and neutralized for spreadsheet formulas.
    const cell = value => {
      let text = value === null ? "" : String(value);
      if (typeof value === "string" && /^(?:\s*[=+@\-]|[\t\r\n])/.test(text)) text = "'" + text;
      return '"' + text.replaceAll('"', '""') + '"';
    };
    const lines = [["month", "month_label", "net_revenue_eur", "data_status", "period_filter", "value_filter", "source"]];
    for (const row of view.rows) {
      lines.push([row.month, row.label, row.value, row.value === null ? "missing" : "provided",
        view.periodLabel, view.filterLabel, "synthetic working dataset"]);
    }
    return lines.map(line => line.map(cell).join(",")).join("\r\n") + "\r\n";
  }

  return { records, periods, validateRows, initialState, reduce, derive, csv };
});
