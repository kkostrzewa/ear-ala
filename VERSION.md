# Pinned regulation version

All quoted regulation text in this repository is from the **eCFR, Title 15, as
of 2026-12-15**. The source XML is stored under `source/ecfr/2026-12-15/` and
is what `tools/sync_check.py` compares the quotes against.

| Provision | eCFR's latest amendment at snapshot | Federal Register |
|---|---|---|
| 15 CFR 734.3 | 2024-07-18 | not recorded yet |
| 15 CFR 734.4 | 2026-12-10 | not recorded yet |
| 15 CFR 734.7 | 2024-05-30 | not recorded yet |
| 15 CFR 734.8 | 2017-01-03 | not recorded yet |
| 15 CFR 734.10 | 2024-10-23 | not recorded yet |
| 15 CFR 734.13 | 2017-01-03 | not recorded yet |
| 15 CFR 734.14 | 2017-01-03 | not recorded yet |
| 15 CFR 734.15 | 2023-09-18 | not recorded yet |
| 15 CFR 734.16 | 2017-01-03 | not recorded yet |
| 15 CFR 734.17 | 2024-04-19 | not recorded yet |
| 15 CFR 734.18 | 2024-05-30 | not recorded yet |
| 15 CFR 734.19 | 2024-12-05 | not recorded yet |
| 15 CFR 734.20 | 2018-10-25 | not recorded yet |
| 15 CFR 734.9 | 2026-11-19 | 91 FR 74976 |
| 15 CFR 740.1 | 2017-01-03 | not recorded yet |
| 15 CFR 740.2 | 2026-12-15 | not recorded yet |
| 15 CFR 740.3 | 2026-12-10 | 91 FR 80867 |
| 15 CFR 740.4 | 2026-12-10 | 91 FR 80867 |
| Supplement No. 1 to Part 740 | 2026-12-10 | not recorded yet |
| 15 CFR 736.1 | 2017-01-03 | not recorded yet |
| 15 CFR 736.2 | 2024-12-05 | not recorded yet |
| 15 CFR 738.1 | 2020-06-29 | not recorded yet |
| 15 CFR 738.2 | 2024-09-06 | not recorded yet |
| 15 CFR 738.3 | 2017-03-15 | not recorded yet |
| 15 CFR 738.4 | 2021-10-05 | 86 FR 54811 |
| Supplement No. 1 to Part 738 | 2026-12-10 | 91 FR 80867 |
| 15 CFR 742.1 | 2026-12-10 | 91 FR 80869 |
| 15 CFR 742.4 | 2025-01-16 | not recorded yet |
| 15 CFR 742.6 | 2026-12-15 | not recorded yet |
| Supplement No. 4 to Part 742 | 2024-12-05 | 89 FR 96817 |
| Supplement No. 7 to Part 742 | 2017-01-03 | 73 FR 58037 |
| 15 CFR 746.8 | 2024-11-01 | 89 FR 87282 |
| Supplement No. 3 to Part 746 | 2024-06-18 | 89 FR 51665 |
| 15 CFR 772.1 | 2026-12-15 | not recorded yet |
| Supplement No. 1 to Part 774 | 2026-12-15 | not recorded yet |

To move to a newer snapshot: fetch the new XML into a new dated folder, run
`python3 tools/sync_check.py check --online`, update each quote whose state is
not `in_sync`, re-review the code under it, then update the hashes in the
`sync.toml` files and this table. Then run
`python3 tools/sync_status.py words`, which counts the section words of the new
snapshot for the coverage figures.

This model is not legal advice and has not been reviewed by an export-control
professional. See `PLAN.md` for its scope and limits.
