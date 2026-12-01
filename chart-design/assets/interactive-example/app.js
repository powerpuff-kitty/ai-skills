/* Open index.html with its sibling files. No server, build step or external assets. */
(function () {
  "use strict";
  const M = window.ChartExampleModel;
  const rows = M.records;
  let state = M.initialState(rows);
  let view = M.derive(rows, state);
  const byId = id => document.getElementById(id);
  const chart = byId("chart");
  const ns = "http://www.w3.org/2000/svg";
  const currency = new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR", minimumFractionDigits: 0, maximumFractionDigits: 2 });
  const amount = value => value === null ? "Missing (null)" : currency.format(value);
  const textElement = (tag, text, attrs = {}) => {
    const node = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (text !== null) node.textContent = text;
    return node;
  };

  function summary() {
    const context = `${view.periodLabel}; ${view.filterLabel.toLowerCase()}.`;
    if (!view.count) return `${context} No matching rows; no total is available.`;
    if (!view.knownCount) return `${context} ${view.count} missing month${view.count === 1 ? "" : "s"}; no known amounts or total are available.`;
    const total = view.total === null
      ? `Known-value subtotal ${amount(view.subtotal)}; complete total unknown.`
      : `Total ${amount(view.total)}.`;
    return `${context} ${view.count} month${view.count === 1 ? "" : "s"}, ${view.missingCount} missing. ${total}`;
  }

  function updateSelection() {
    for (const mark of chart.querySelectorAll(".mark")) {
      const selected = mark.dataset.month === state.selected;
      mark.setAttribute("aria-pressed", String(selected));
      mark.setAttribute("tabindex", selected ? "0" : "-1");
    }
    const description = view.selected
      ? `${view.selected.label}: ${amount(view.selected.value)}. ${view.selected.value === null ? "No amount was supplied; this is not zero." : view.selected.value === 0 ? "An observed zero was supplied." : "Provided monthly net revenue."}`
      : "No month is available in this filtered view.";
    if (byId("details").textContent !== description) byId("details").textContent = description;
  }

  function inspect(action, focus = false) {
    state = M.reduce(rows, state, action);
    view = M.derive(rows, state);
    updateSelection();
    if (focus) chart.querySelector(`[data-month="${state.selected}"]`)?.focus();
  }

  function select(month, focus = false) { inspect({ type: "select", value: month }, focus); }

  function renderChart() {
    const focusedMonth = chart.contains(document.activeElement) ? document.activeElement.dataset.month : null;
    chart.replaceChildren();
    chart.toggleAttribute("hidden", !view.count);
    byId("empty").hidden = Boolean(view.count);
    if (!view.count) { updateSelection(); return; }
    const width = Math.max(260, Math.round(byId("chart-shell").clientWidth));
    const height = 360;
    const left = 42, right = 10, top = 36, bottom = 300;
    const step = (width - left - right) / view.count;
    const barWidth = Math.min(64, step * .5);
    const y = value => top + (250 - value) / 300 * (bottom - top);
    chart.setAttribute("viewBox", `0 0 ${width} ${height}`);
    chart.append(textElement("title", "Interactive monthly net revenue, EUR", { id: "chart-title" }));
    chart.append(textElement("text", "EUR · fixed scale", { x: left, y: 17, fill: "#3e5869", "font-size": 12 }));
    for (const tick of [-50, 0, 50, 100, 150, 200, 250]) {
      chart.append(textElement("line", null, { x1: left, x2: width - right, y1: y(tick), y2: y(tick), class: tick === 0 ? "zero" : "grid" }));
      chart.append(textElement("text", tick, { x: left - 8, y: y(tick) + 4, "text-anchor": "end", "font-size": 11, fill: "#3e5869" }));
    }
    view.rows.forEach((row, index) => {
      const center = left + step * (index + .5);
      const mark = textElement("g", null, { class: "mark", role: "button", "data-month": row.month,
        "aria-label": `${row.label}, ${amount(row.value)}`, "aria-pressed": "false", tabindex: "-1" });
      mark.append(textElement("rect", null, { class: "hit", x: left + step * index + 2, y: top - 8,
        width: Math.max(1, step - 4), height: bottom - top + 44, rx: 4 }));
      if (row.value !== null && row.value !== 0) {
        mark.append(textElement("rect", null, { class: "bar", x: center - barWidth / 2,
          y: Math.min(y(0), y(row.value)), width: barWidth, height: Math.abs(y(row.value) - y(0)) }));
      } else if (row.value === 0) {
        mark.append(textElement("line", null, { class: "zero-mark", x1: center - barWidth / 2, x2: center + barWidth / 2, y1: y(0), y2: y(0) }));
      }
      const label = row.value === null ? "Missing" : amount(row.value);
      mark.append(textElement("text", label, { x: center, y: row.value !== null && row.value < 0 ? y(row.value) + 18 : y(row.value ?? 0) - 12,
        "text-anchor": "middle", "font-size": 11, "font-weight": 650, fill: "#173144" }));
      mark.append(textElement("text", row.label.slice(0, 3), { x: center, y: bottom + 24, "text-anchor": "middle", "font-size": 12, fill: "#173144" }));
      mark.addEventListener("pointerenter", () => inspect({
        type: "hover", value: row.month,
        focusedMonth: chart.contains(document.activeElement) ? document.activeElement.dataset.month : null,
      }));
      mark.addEventListener("focus", () => select(row.month));
      mark.addEventListener("click", () => select(row.month, true));
      mark.addEventListener("keydown", event => {
        const key = event.key;
        let next = index;
        if (key === "ArrowLeft") next = Math.max(0, index - 1);
        else if (key === "ArrowRight") next = Math.min(view.count - 1, index + 1);
        else if (key === "Home") next = 0;
        else if (key === "End") next = view.count - 1;
        else if (key !== "Enter" && key !== " ") return;
        event.preventDefault();
        select(view.rows[next].month, true);
      });
      chart.append(mark);
    });
    updateSelection();
    if (focusedMonth && view.rows.some(row => row.month === focusedMonth)) {
      chart.querySelector(`[data-month="${focusedMonth}"]`)?.focus();
    }
  }

  function render() {
    view = M.derive(rows, state);
    state = view.state;
    byId("period").value = state.period;
    byId("losses").checked = state.lossesOnly;
    byId("summary").textContent = summary();
    byId("table-caption").textContent = `${view.periodLabel} · ${view.filterLabel} · ${view.count} rows · synthetic data`;
    const body = byId("table-rows");
    body.replaceChildren();
    for (const row of view.rows) {
      const tr = document.createElement("tr");
      for (const [index, value] of [row.label, amount(row.value), row.value === null ? "Missing" : "Provided"].entries()) {
        const cell = document.createElement(index === 0 ? "th" : "td");
        if (index === 0) cell.scope = "row";
        cell.textContent = value;
        tr.append(cell);
      }
      body.append(tr);
    }
    if (!view.count) {
      const cell = document.createElement("td");
      cell.colSpan = 3;
      cell.textContent = "No matching rows. The CSV contains column headers only.";
      const tr = document.createElement("tr");
      tr.append(cell);
      body.append(tr);
    }
    renderChart();
  }

  function dispatch(type, value) { state = M.reduce(rows, state, { type, value }); render(); }
  byId("period").addEventListener("change", event => dispatch("period", event.target.value));
  byId("losses").addEventListener("change", event => dispatch("losses", event.target.checked));
  byId("reset").addEventListener("click", () => dispatch("reset"));
  byId("download").addEventListener("click", () => {
    const blob = new Blob([M.csv(M.derive(rows, state))], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `synthetic-net-revenue-${state.period}${state.lossesOnly ? "-losses" : ""}.csv`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  render();
  let resizeFrame;
  const resize = () => { cancelAnimationFrame(resizeFrame); resizeFrame = requestAnimationFrame(renderChart); };
  if (typeof ResizeObserver === "function") new ResizeObserver(resize).observe(byId("chart-shell"));
  else window.addEventListener("resize", resize);
})();
