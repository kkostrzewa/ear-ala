# Instructions for agents working in this repository

Read `PLAN.md` and `README.md` first.

## Disclaimer: always keep it

This project must always say that it is not legal advice.

* Keep the disclaimer block in `README.md` and the disclaimer in `NOTICE`.
  Both must contain the exact sentence "This project is not legal advice."
* Do not remove, weaken or move the disclaimer below the fold of `README.md`.
  Reword it only if the sentence above stays.
* Do not remove `check_disclaimer` from `tools/sync_check.py`. Run
  `python3 tools/sync_check.py check` before every commit; it fails if the
  sentence is missing.
* Any new user-facing document (a guide, a web page, generated output meant
  for people) carries the same disclaimer.

## License

Apache-2.0 (`LICENSE`, `NOTICE`). Quoted regulation text and `source/` are
U.S. Government works in the public domain.
