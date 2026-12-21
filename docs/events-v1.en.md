# JSONL v1 contract

[Français](events-v1.md)

One UTF‑8 JSON object per line; no blank lines. Required and exclusive fields:
- `schema`: integer 1, not a boolean.
- `id`, `task`: opaque IDs, 1–64 ASCII letters, digits, dot, hyphen or underscore, starting with a letter or digit.
- `revision`: positive integer, up to 2³¹ − 1.
- `kind`: `event_accepted`, `decision_recorded`, `action_observed`, or `effect_confirmed`.
- `parent`: null for `event_accepted`; otherwise the ID of an earlier record of the immediately previous kind for the same task and revision.

Limit: 10,000 lines of at most 16,384 bytes each, including the line ending. No real names, instructions to execute, business or personal data. Identical repeated records with the same ID are counted as duplicates; conflicting reuse of the same ID is rejected. Distinct IDs are never merged. Input order is declaration order, not a verified timestamp. Evidence from one branch cannot support another. Multiple branches make the summary indeterminate; inspect their relationships separately.

`validate` returns `valid`, `unique_events` and `duplicates_input`. `summarize` returns the selected `task` and `revision`, `state` (kind or `unknown`), `unknown_reason` (`null`, `no_events` or `multiple_branches`), per-kind `counts`, `duplicates_input` for the whole input, and `meaning: declared_records_only_not_independent_verification`.

`effect_confirmed` is a source claim. The CLI does not verify signatures, attestations, source identity, or actual effects. Exit 0 means structurally valid input. Missing evidence is neither a rejection of the underlying task nor an instruction to retry. Exit 2 means invalid, unreadable or unavailable input, with no partial result. The CLI reader neither connects to a network nor writes a log. Use a controlled, stable regular file or stdin. Do not rely on the reader for storage isolation or integrity or hand it a network-mounted volume or directory writable by untrusted parties.

Do not pass secrets as CLI arguments: the argument parser may echo an invalid argument in diagnostics. Record-validation errors do not echo JSONL content.
