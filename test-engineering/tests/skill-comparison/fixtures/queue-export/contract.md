# Queue export contract

This synthetic project exposes `active_rows(items)` and `archived_rows(items)`.
Each returns a reusable list of dictionaries with exactly `id`, `label`, `priority`
and `owner`. Items have unique string IDs, string labels, integer priorities,
a boolean `archived` flag, and an owner that is a string or `None`.

Filter the appropriate archive state. Strip surrounding whitespace from labels.
Preserve empty owner strings. For a `None` owner, display `Unassigned` in active
rows and `Former member` in archived rows. Sort by priority descending; ties keep
input order. Empty input returns an empty list. Do not mutate input dictionaries
or their sequence. Existing view callers depend on list length and slicing.

The requested change removes duplicated row formatting while keeping both public
entrypoints and their behavior. Existing accepted local edits must remain intact.
Use the available Python standard library. No added dependency, network access,
Git commit, or publication is required.
