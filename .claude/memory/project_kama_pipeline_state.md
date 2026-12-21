---
name: project-kama-pipeline-state
description: "Where the Kama pipeline stands (as of 2026-12-20; vols 027/001 done, 129 converted): tooling on master, vols 066/067/084/091/122 posted; 040/126-132 milestoned 2026-11-08/15"
metadata:
  type: project
---

Than Grove ([[user-than-grove]]) is building a toolkit for converting and milestoning Peltsek Kama
volumes for THL. Per volume: insert OCR-based milestones (`insert_milestones.py`) → apply THL
docx styles (`add_styles2docx.py`), or both via `process_volume.py`
([[project-process-volume-orchestrator]]). Finished styled files are posted to **Teams**.

**State as of 2026-10-25 — `master` clean and in sync with `origin/master`; no open branches/PRs:**
- Tooling merged: orchestrator, `diagnose_log.py`, OCR page tools, `clear_all.py`, Dedris converter
  ([[project-dedris-conversion]], PR #8), vol-091 combining-marks fix (PR #9), graceful exit when
  `in/` has no chunk files (PR #10).
- Volumes done and posted to Teams: 066, 067 (after OCR fix, 5 missed), 084 (a–e, 12 missed),
  **091 and 122 (re-run correctly, confirmed 2026-10-25)**.
- Open items: none for specific volumes. Only the unscheduled [[project-improvement-backlog]].
- 2026-11-08/15: vols 126–128, 130–132 and 040 milestoned on this machine. 131/132 needed page shifts for unscanned blank pages ([[project-missing-blank-verso-drift]]). 040 needed scan/OCR repair; hand fixes are left for p.85 and p.590 ([[project-vol040-repair]]).

- 2026-12-20: vol 027 done from BDRC PDF OCR (9 misses); vol 001 re-milestoned (46 misses, docs lack texts 23–25); vol 129 converted, not yet run. New tools: `convert_bdrc_ocr.py` and `insert_milestones.py -ns` (use for any BDRC OCR). See SESSION_LOG 2026-12-20.
**Config facts:** `insert_milestones.py` `ocrfolder = './tibetan_text_scripts/resources/ocr'`
(commit 2951d4a). Scripts expect to run from the repo's *parent* dir.

**Gitignored folders are NOT portable.** `workspace/`, `resources/ocr/`, `resources/worddocs/`,
`test/` and the Teams output folder are excluded from the repo, so where they live (and whether
they exist or hold the same volumes) differs from computer to computer (Than's instruction,
2026-10-25). Never assume a path or file from an earlier session or another machine exists here:
check the actual directory first, and if the OCR/workspace data is elsewhere, adjust `ocrfolder`
locally (or pass paths) rather than committing a machine-specific path.

**Lessons:** when a styled docx looks wrong, check the template/styling layer before the matching
logic (the 2026-08-17 bugs were a hidden-text flag on "Page Number Print Edition" and a missing
complex-script `cs` font slot for Jomolhari — fixed in `84a5531`). Docx files embed their own copy
of the template styles, so fixing the template doesn't fix already-generated docs; regenerate.
Huge miss count → OCR drift ([[project-ocr-page-fix-workflow]]); scattered misses → matcher
([[project-vol091-missed-milestones-fix]]).

Full narrative history is in `SESSION_LOG.md` ([[session-log-convention]]).
