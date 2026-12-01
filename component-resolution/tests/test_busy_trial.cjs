/* Scoped checks of trusted synthetic handler source, without a Vue runtime.
 * This extracts the known fixture's script body; it is not a general SFC parser
 * or a sandbox for arbitrary code. It does not test DOM/reactivity/accessibility.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const baseline = fs.readFileSync(path.join(__dirname, 'fixtures/project/src/ProfileForm.vue'), 'utf8');
const candidate = fs.readFileSync(path.join(__dirname, 'observed/profile-busy/ProfileForm.vue'), 'utf8');

function form(source, saveProfile) {
  const match = source.match(/<script setup lang="ts">([\s\S]*?)<\/script>/);
  assert.ok(match, 'known fixture script is required');
  const body = match[1]
    .replace(/^import .*$/gm, '')
    .replace(/^const props = defineProps<[^\n]*>\(\)\s*$/m, '');
  assert.ok(!body.includes('defineProps'), 'unsupported fixture prop syntax');
  return new Function('ref', 'props', body + '\nreturn { submit, message, busy: typeof busy === "undefined" ? undefined : busy };')(
    value => ({ value }), { saveProfile });
}

function deferred() {
  let resolve, reject;
  const promise = new Promise((ok, no) => { resolve = ok; reject = no; });
  return { promise, resolve, reject };
}

async function checkPending(source) {
  const pending = deferred();
  let calls = 0;
  const state = form(source, () => { calls += 1; return pending.promise; });
  const first = state.submit();
  const second = state.submit();
  try {
    assert.equal(calls, 1, 'pending submission must not start another request');
    assert.equal(state.busy.value, true);
  } finally {
    pending.resolve();
    await Promise.all([first, second]);
  }
  assert.equal(state.busy.value, false);
  assert.equal(state.message.value, 'Profile saved.');
  await state.submit();
  assert.equal(calls, 2, 'successful completion must permit another submission');
}

test('baseline reproduces duplicate pending requests', async () => {
  const pending = deferred();
  let calls = 0;
  const state = form(baseline, () => { calls += 1; return pending.promise; });
  const first = state.submit(), second = state.submit();
  assert.equal(calls, 2);
  pending.resolve();
  await Promise.all([first, second]);
});

test('candidate suppresses overlap and permits submission after success', async () => {
  await checkPending(candidate);
});

test('rejection restores availability and allows a successful retry', async () => {
  let pending = deferred();
  let calls = 0;
  const state = form(candidate, () => { calls += 1; return pending.promise; });
  const first = state.submit();
  pending.reject(new Error('synthetic failure'));
  await first;
  assert.equal(state.busy.value, false);
  assert.equal(state.message.value, 'Could not save your profile. Try again.');
  pending = deferred();
  const retry = state.submit();
  assert.equal(calls, 2);
  assert.equal(state.busy.value, true);
  pending.resolve();
  await retry;
  assert.equal(state.busy.value, false);
  assert.equal(state.message.value, 'Profile saved.');
});

test('synchronous callback failure also clears busy state', async () => {
  const state = form(candidate, () => { throw new Error('synthetic synchronous failure'); });
  await state.submit();
  assert.equal(state.busy.value, false);
  assert.equal(state.message.value, 'Could not save your profile. Try again.');
});

test('a candidate without its request guard is rejected', async () => {
  const wrong = candidate.replace('if (busy.value) return', '// intentionally omitted guard');
  assert.notEqual(wrong, candidate, 'mutation must change the known candidate');
  await assert.rejects(checkPending(wrong), /pending submission must not start another request/);
});
