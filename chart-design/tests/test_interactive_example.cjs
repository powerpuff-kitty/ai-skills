const test = require("node:test");
const assert = require("node:assert/strict");
const M = require("../assets/interactive-example/model.js");

test("initial view preserves missing, negative and observed-zero states", () => {
  const view = M.derive(M.records, M.initialState());
  assert.equal(view.count, 6);
  assert.equal(view.knownCount, 5);
  assert.equal(view.missingCount, 1);
  assert.equal(view.subtotal, 400);
  assert.equal(view.total, null);
  assert.equal(view.rows.find(row => row.month === "2026-02").value, null);
  assert.equal(view.rows.find(row => row.month === "2026-04").value, -10);
  assert.equal(view.rows.find(row => row.month === "2026-06").value, 0);
});

test("period changes reconcile rows, selection and aggregate", () => {
  let state = M.reduce(M.records, M.initialState(), { type: "select", value: "2026-01" });
  state = M.reduce(M.records, state, { type: "period", value: "q2" });
  const view = M.derive(M.records, state);
  assert.deepEqual(view.rows.map(row => row.month), ["2026-04", "2026-05", "2026-06"]);
  assert.equal(view.selected.month, "2026-04");
  assert.equal(view.subtotal, 190);
  assert.equal(view.total, 190);
  assert.equal(view.missingCount, 0);
});

test("loss-only filtering retains signed values and excludes nulls explicitly", () => {
  const state = M.reduce(M.records, M.initialState(), { type: "losses", value: true });
  const view = M.derive(M.records, state);
  assert.deepEqual(view.rows.map(row => row.value), [-10]);
  assert.equal(view.total, -10);
  assert.equal(view.selected.month, "2026-04");
  assert.equal(view.filterLabel, "Negative months only");
});

test("empty time range stays empty and unknown, with no stale selected value", () => {
  const state = M.reduce(M.records, M.initialState(), { type: "period", value: "q3" });
  const view = M.derive(M.records, state);
  assert.equal(view.count, 0);
  assert.equal(view.selected, null);
  assert.equal(view.total, null);
  assert.equal(view.subtotal, null);
  assert.equal(M.csv(view).trim().split("\r\n").length, 1);
});

test("combined filters can produce an empty result without redefining zero", () => {
  let state = M.reduce(M.records, M.initialState(), { type: "period", value: "q1" });
  state = M.reduce(M.records, state, { type: "losses", value: true });
  assert.equal(M.derive(M.records, state).count, 0);
  assert.equal(M.derive(M.records, state).total, null);
  const zero = [{ month: "2026-01", label: "Zero", value: 0 }];
  assert.equal(M.derive(zero, M.initialState(zero)).total, 0);
});

test("all-missing input never produces an observed zero subtotal", () => {
  const rows = [{ month: "2026-01", label: "January", value: null }];
  const view = M.derive(rows, M.initialState(rows));
  assert.equal(view.count, 1);
  assert.equal(view.knownCount, 0);
  assert.equal(view.total, null);
  assert.equal(view.subtotal, null);
});

test("reset restores initial filters and selection without mutating source rows", () => {
  const before = JSON.stringify(M.records);
  let state = M.reduce(M.records, M.initialState(), { type: "period", value: "q3" });
  state = M.reduce(M.records, state, { type: "losses", value: true });
  state = M.reduce(M.records, state, { type: "reset" });
  assert.deepEqual(state, M.initialState());
  assert.equal(JSON.stringify(M.records), before);
});

test("focused inspection survives another month's hover and focus restoration", () => {
  let state = M.reduce(M.records, M.initialState(), { type: "select", value: "2026-01" });
  const before = M.derive(M.records, state);
  state = M.reduce(M.records, state, { type: "hover", value: "2026-05", focusedMonth: "2026-01" });
  const hovered = M.derive(M.records, state);
  assert.equal(hovered.selected.month, "2026-01");
  assert.equal(hovered.selected.value, 120);
  assert.equal(hovered.state.selected, before.state.selected);
  assert.equal(M.csv(hovered), M.csv(before));
  // A rerender restores the actual focused mark; its focus event must be idempotent.
  state = M.reduce(M.records, state, { type: "select", value: "2026-01" });
  assert.deepEqual(M.derive(M.records, state), hovered);
});

test("explicit activation and unfocused hover can still change inspection", () => {
  let state = M.reduce(M.records, M.initialState(), { type: "select", value: "2026-05" });
  assert.equal(M.derive(M.records, state).selected.value, 200);
  state = M.reduce(M.records, state, { type: "hover", value: "2026-06", focusedMonth: null });
  assert.equal(M.derive(M.records, state).selected.value, 0);
  state = M.reduce(M.records, state, { type: "hover", value: "2026-02", focusedMonth: null });
  assert.equal(M.derive(M.records, state).selected.month, "2026-02");
  assert.equal(M.derive(M.records, state).selected.value, null);
});

test("CSV includes exactly the filtered view and preserves missing versus zero", () => {
  const all = M.csv(M.derive(M.records, M.initialState()));
  assert.match(all, /"2026-02","February 2026","","missing"/);
  assert.match(all, /"2026-06","June 2026","0","provided"/);
  const state = M.reduce(M.records, M.initialState(), { type: "losses", value: true });
  const result = M.csv(M.derive(M.records, state));
  assert.equal(result.trim().split("\r\n").length, 2);
  assert.match(result, /"2026-04","April 2026","-10","provided"/);
  assert.match(result, /"Negative months only"/);
  assert.doesNotMatch(result, /2026-01|2026-02|2026-05/);
});

test("untrusted CSV text is quoted and formula-prefixed; numeric negatives stay numeric", () => {
  const rows = [{ month: "2026-01", label: '=HYPERLINK("elsewhere","name")', value: -7 }];
  const result = M.csv(M.derive(rows, M.initialState(rows)));
  assert.match(result, /"'=HYPERLINK\(""elsewhere"",""name""\)"/);
  assert.match(result, /,"-7","provided"/);
  const spaced = [{ month: "2026-01", label: "  =1+1", value: 7 }];
  assert.match(M.csv(M.derive(spaced, M.initialState(spaced))), /"'  =1\+1"/);
});

test("invalid plotting grain and nonfinite values are rejected", () => {
  assert.throws(() => M.initialState([M.records[0], M.records[0]]), /unique/);
  assert.throws(() => M.initialState([{ month: "2026-13", label: "Invalid", value: 1 }]), /YYYY-MM/);
  assert.throws(() => M.initialState([{ month: "2026-01", label: "Invalid", value: NaN }]), /finite/);
  assert.throws(() => M.reduce(M.records, M.initialState(), { type: "period", value: "unknown" }), /Unknown period/);
  assert.throws(() => M.reduce(M.records, M.initialState(), { type: "period", value: "toString" }), /Unknown period/);
});
