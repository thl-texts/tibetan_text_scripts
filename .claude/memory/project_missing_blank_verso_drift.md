---
name: kama-missing-blank-verso-drift
description: "Kama volume milestone page drift is usually an unscanned blank verso after a text's last page; find via margin page numbers or ༄༅ parity; fix with insert_milestones -b or adjust_pg_nums"
metadata:
  node_type: memory
  type: project
  originSessionId: 881d90c1-04bb-4161-9f2f-73528550aa3d
  modified: 2026-11-16T00:36:40.875Z
---

When a Kama `-pgd.docx` starts with correct page milestones but ends N pages low (seen vols 131, 132 on 2026-11-15), the cause has been the blank back page after a text's closing page (short page ending མཪྴ་ལམ།། etc.) not being scanned, before the next text's 1-line title page.

**How to find it:** in `resources/ocr/kama-vol-NNN.txt`, list each `out__NNNN.tif` page with whether its first line starts with ༄༅ (OCR sometimes renders it `་༅`, so test for `༅` in the first few characters) and its line count. ༄༅ marks odd printed pages; the scan-number parity of the ༄༅ pages flips at each missing blank. Title pages are 1-line pages.

**Better fix (before running):** pass the missing printed page numbers to `insert_milestones.py -b` (e.g. `process_volume.py -v 40 -a -m -- -s 6 -b 98,340,414`); it inserts an empty page milestone and keeps numbering correct (used for vol 40, 2026-11-15). The printed page numbers can be read from the right margin of the scans with `tesseract --psm 7` on a cropped strip. `-br <page>` forces the switch to the next Word doc when a text's start gets missed at a doc boundary.

**Fix after the fact:** `adjust_pg_nums.py -d 1 -s <first wrong page>` per gap, run in order. Each later start page is the old number plus the shifts already applied. The script overwrites its `-bak.docx` on each run, so copy the original first if you need to keep it. See [[project-ocr-page-fix-workflow]].
