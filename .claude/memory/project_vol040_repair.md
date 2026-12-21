---
name: kama-vol-040-repair
description: "Kama vol 040 (2026-11-15) — scans renumbered 1–800 after deleting a duplicate, OCR spliced/edited, milestones run with -b/-br; hand fixes left"
metadata:
  node_type: memory
  type: project
  originSessionId: 881d90c1-04bb-4161-9f2f-73528550aa3d
  modified: 2026-11-16T00:36:30.885Z
---

Kama vol 040 was milestoned on 2026-11-15 with `process_volume.py -v 40 -a -m -- -s 6 -b 98,340,414,590,592,658,758 -br 679`, missing 23 of 4645 milestones. The user said "all done" after that run.

Data changes outside git (not recoverable from the repo):
- `catalogs/Kama/scans/kama-vol-040/`: scans 757–800 rotated 180°. The old `out_0666.tif` (a duplicate of printed p.752) was deleted and 667–801 renamed down to 666–800. So **scan numbers from 666 on differ from older references by one**.
- OCR `tibetan_text_scripts/resources/ocr/kama-vol-040.txt` is the working copy, and `Kama/ocr/kama-vol-040-fixed.txt` matches it. Changes: pages 755–800 replaced from the re-OCR in `Kama/ocr/kama-040-new/`, page 666 removed and later headers renumbered, and a noise line removed from page 678.
- `Kama/scans/kama-vol-040-0755-0800.pdf` holds what are now scans 754–799, but its name wasn't updated.

Left for hand fixes:
- p.85: the OCR for scan 90 is empty.
- p.590: never scanned, so its line milestones and 591.1–591.5 are missing.

Full write-up is in `tibetan_text_scripts/SESSION_LOG.md` (2026-11-15). See [[kama-missing-blank-verso-drift]].
