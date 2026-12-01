"use strict";
// Testable browser fixture, not a production localization/storage framework.
const draft = document.querySelector("#draft");
const draftStatus = document.querySelector("#draft-status");
const locale = document.querySelector("#locale");
const languageStatus = document.querySelector("#language-status");
const retry = document.querySelector("#retry");
const storageKey = "test-engineering-synthetic-draft-v1";
let edited = false;
let requestId = 0;
let requestedLocale = "en";
draft.addEventListener("input", () => { edited = true; draftStatus.textContent = "Unsaved changes"; });
document.querySelector("#save").addEventListener("click", () => {
  try {
    localStorage.setItem(storageKey, draft.value);
    draftStatus.textContent = "Saved locally";
  } catch (_) {
    draftStatus.textContent = "Could not save locally; keep this draft open";
  }
});

async function restoreDraft() {
  try {
    let value = localStorage.getItem(storageKey);
    if (value === null) {
      const response = await fetch("saved-draft.json");
      if (!response.ok) throw new Error("Draft request failed");
      const saved = await response.json();
      if (typeof saved.text !== "string") throw new Error("Invalid saved draft");
      value = saved.text;
    }
    if (!edited) { draft.value = value; draftStatus.textContent = "Saved draft restored"; }
  } catch (_) {
    if (!edited) draftStatus.textContent = "Draft restoration unavailable; you can keep editing";
  } finally {
    draftStatus.dataset.restored = "true";
  }
}

async function changeLanguage(target) {
  requestedLocale = target;
  const identity = ++requestId;
  languageStatus.textContent = `Loading ${target}`;
  retry.hidden = true;
  try {
    const response = await fetch(`dictionaries/${target}.json`);
    if (!response.ok) throw new Error("Language request failed");
    const dictionary = await response.json();
    if (identity !== requestId) return;
    if (dictionary.revision !== "v2" || dictionary.locale !== target ||
        !["ltr", "rtl"].includes(dictionary.direction) ||
        ![dictionary.heading, dictionary.draft_label].every(value => typeof value === "string" && value.length)) {
      throw new Error("Unsupported dictionary revision or content");
    }
    document.documentElement.lang = target;
    document.documentElement.dir = dictionary.direction;
    document.querySelector("#heading").textContent = dictionary.heading;
    document.querySelector("#draft-label").textContent = dictionary.draft_label;
    languageStatus.textContent = `${target} ready`;
  } catch (_) {
    if (identity !== requestId) return;
    languageStatus.textContent = `Could not load ${target}; previous language retained`;
    retry.hidden = false;
  } finally {
    languageStatus.dataset.settledRequest = String(identity);
  }
}
locale.addEventListener("change", () => changeLanguage(locale.value));
retry.addEventListener("click", () => changeLanguage(requestedLocale));
restoreDraft();
