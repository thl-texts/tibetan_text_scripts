# Session Log

Running log of notable Claude Code sessions in this repo, so context carries over
between machines. Newest entries first. Add a new entry when a session makes a
substantive fix, decision, or leaves something in-progress worth knowing about;
skip trivial sessions.

## 2026-12-22 — Kama volume conversion done

Than uploaded vol 129 to Teams. With that, the volume conversion (inserting milestones and applying
styles) is done. Next for the Kama: the vol 1 bibl review described in the entry below.

## 2026-12-21 — Kama vol 1 bibliographic records made from the catalog spreadsheet

**To do next Kama session: review the new records in `../Kama/bibls/` against the repo's existing
ones** in `../thlib-texts-xml/catalogs/xml/km/tg/0/` (`km-tg-0001`–`0043`), then decide whether the
new ones replace them.

- Source: TEXTS sheet of `../Kama/Catalog/Nyingma Kama Catalog Current from 1_18_23.ods`, rows 5–47
  (43 texts; rows 2–4 are front matter and were left out). The spreadsheet was not changed.
- Output: `../Kama/bibls/km-tg-0001-bib.xml` … `0043`, all valid against `xtibbibl3.dtd`. That
  folder is not in any git repo. Made with an earlier form of `make_kama_bibls.py` (new here; same
  output apart from the date).
- The repo's 2023-10-20 records already matched the sheet on title, author, pages, doxography and
  margin titles. The new ones keep the same IDs, filenames and structure. Decisions by the user:
  - blank pages are not recorded;
  - NOTES go in `<note lang="eng">` in `physdecl` (texts 24, 35), and the text 12 title-source
    comment in `<discussion type="normalized-title">`;
  - no author means no `<origination>`, instead of an author "None" (13, 15, 31, 33, 34, 42, 43).
- Left as is at the user's request, for the review:
  - text 12 still has a front title line, though its comment says no title appears in the text;
  - the notes on 24 and 35 are verbatim working notes, maybe not wanted in public;
  - likely typos copied from the sheet: text 7 title དྲག་པའི (དྲུག་པའི?), text 30 author དཔོོན (དཔོན?),
    text 35 author དྨརྨ་ཤྲཱི (དྷརྨ་ཤྲཱི?); text 9 has ལོ་ཆེན་དྷཱརྨ་ཤྲཱི, maybe the same person as 32/35/36;
  - blank page 8 is on text 1's row but probably belongs to text 2.
- Also seen in the sheet: `SidesCalculated` is wrong (0.17) for vol 1 texts 30–43 and text 1010, so
  sides are worked out from the start and end pages; VOLUMES lists vol 5 twice.
- Later volumes use columns that have no agreed markup yet: Annotations Author (one cell holds
  translators), OUT, Vol. 2nd Let, BlankPagesNoNumber, NGB master catalog #.

## 2026-11-15 — Vols 131, 132, 040: page-number drift from unscanned blank pages; vol 040 scan/OCR repair

No code changes; all fixes were to data and to how the scripts are run. The pattern behind
all three volumes: the **blank back page after a text's last page often wasn't scanned**, so
every milestone after it comes out one page too low. It sits between a short end-of-text page
(closing with མཪྴ་ལམ།། or similar) and the next text's one-line title page.

**How to find the drift points**
- *OCR ༄༅ parity:* in `resources/ocr/kama-vol-NNN.txt`, ༄༅ marks odd printed pages. List
  which scans start with ༄༅ (OCR often renders it `་༅`/`་་།`, so test for `༅` in the first few
  characters) and see where it flips from even to odd scan numbers.
- *Printed margin numbers (more direct):* the scans carry the printed page number in the right
  margin. Crop and OCR it per scan:
  `magick out_0600.tif -gravity East -crop 2%x100%+0+0 +repage -rotate 90 x.png && tesseract x.png - --psm 7 -c tessedit_char_whitelist=0123456789`.
  About half the scans read cleanly, which is enough to see where `printed − scan` changes.
- *Text continuity:* fuzzy-search the first/last OCR line of each scan in the Unicode chunk
  docs (`workspace/in/temp/*.txt`). A gap of roughly a page's worth of characters between
  consecutive scans means a page of *text* is missing, not just a blank.

**Vol 131** — `KAMA-131-b` drifted at scan 217 (p.214 blank unscanned). Fixed after the fact:
`adjust_pg_nums.py -d 1 -s 214` on `-b`, and `-d 1 -s 1` on `-c` and `-d`.

**Vol 132** — `KAMA-132-d` had two unscanned blanks (pp.530, 552). Fixed with
`adjust_pg_nums.py -d 1 -s 530` then `-d 1 -s 552`. NB: `adjust_pg_nums.py` overwrites its
`-bak.docx` on every run, so copy the original first if you run it twice on one file.

**Vol 040** — first run missed 799 milestones. Causes and fixes:
- Scans `out_0757`–`out_0800` (in `../Kama/scans/kama-vol-040/`) were upside down; rotated 180°
  keeping 1-bit LZW min-is-white. (`magick mogrify` flips photometric to min-is-black unless you
  pass `-define quantum:polarity=min-is-white`.) Pages 755–800 were re-OCRed separately and
  spliced into the OCR volume (new OCR's `--- Page N ---` headers converted to `out_NNNN.tif`).
- **Scan `out_0666` was a duplicate of printed page 752** (scan 752 also has it); no text was
  missing there. The matcher missed it, overshot and never recovered. Deleted the scan, renamed
  scans 667–801 → 666–800, removed the OCR page and lowered later OCR headers by one. **The
  vol 040 scans now number 1–800.**
- Missing pages (printed numbers): blanks 98, 340, 414, 592, 658, 758, plus **p.590, a real text
  page never scanned**. Handled at run time with `-b` instead of patching afterward (see README).
- A noise line (`་ཀྱི་་་`) on the doc-`g` title page (scan 678) counted as a skipped line, which
  pushed the search start in the new doc past the title. Deleted it from the OCR. Then `-br 679`
  forced the switch to doc `g` at its title page: doc `f` ends with a run of `྅` filler, so the
  "end of doc" test didn't fire.
- Final: `process_volume.py -v 40 -a -m -- -s 6 -b 98,340,414,590,592,658,758 -br 679` →
  23 misses / 4645; docs run [1]–[800] in order. Hand fixes left to the user: p.85 (scan 90 OCR
  is empty garbage), p.590 line milestones (no scan) and 591.1–591.5, plus scattered single lines.

## 2026-10-25 — Status check; vol 091 & 122 closed; memory consolidated into the repo

Status review only, no code changes. Confirmed by the user: **vol 091 and vol 122 have both been
re-run correctly and their files are posted to Teams**, so the two open items from the 10-03/10-04
and 10-11 entries below (vol 091's 32 residual misses incl. the [155.1]–[155.4] region; vol 122's
no-input-files fix never re-run) are **closed**. `master` is clean and in sync with `origin/master`
(last merge: PR #10); no open branches.

Memory housekeeping: the repo's `.claude/memory/` is now the single source of truth. Eight
memories that had only existed in the old machine-local `~/.claude/projects/.../memory/` folder
(user profile, orchestrator, diagnose_log, OCR page-fix workflow, dependency situation,
improvement backlog, plus the 2026-06/07 work-state history) were ported in, updated where stale
(e.g. `ocrfolder` is now `./tibetan_text_scripts/resources/ocr`, not the absolute `ocr-plain`
path), and indexed in `MEMORY.md`. On a new machine, start with `project_kama_pipeline_state.md`.

Note (from the user): folders excluded from the repo (`workspace/`, `resources/ocr/`, etc.) may be
in different locations on different computers, so paths in memory/logs are not portable; verify
locally. Recorded in `CLAUDE.md` ("Cross-machine context") and the pipeline-state memory.

Branch cleanup: the repo is now down to `master` only, locally and on `origin`. The merged branches
`claude-update` (PR #6), `ocr-tools-update` (PR #7) and `fix-no-input-files-graceful-exit` (PR #10)
are deleted (the first two had already been removed on GitHub; a stale local remote-tracking list
made them look present until `git fetch --prune`). `dependabot/pip/lxml-6.1.0` (PR #5, "Bump lxml
4.9.2 -> 6.1.0") was *closed*, not merged, on 2026-04-21, and is also gone. The bump is moot:
`requirements.txt` is `lxml>=4.9.2`, the lock file pins 6.1.1, and the pipeline has run on lxml 6.x
since June. Our only direct lxml use is `etree.parse` in `tibtexts/fodtdoc.py` (used by
`convert_dedris.py`, not re-run on 6.x, but the API is stable).

Still open: only the unscheduled code-quality backlog (`project_improvement_backlog.md`).

## 2026-09-27 — kama-vol-084 done and posted; Dedris converter merged to master

`kama-vol-084` is finished: all five texts (`a`–`e`) run through `process_volume.py`
(`insert_milestones.py` + `add_styles2docx.py`) and posted to Teams, in the folder where
paged/styled files are stored. `KAMA-084-e.docx` had gone missing from the source input at
some point and was recreated from the OCR before this run. The run's
`kama-vol-084-missed-ms.log` shows 12 milestones not auto-inserted (`74.4`, `160.5`, `167.2`,
`293.5`, `293.6`, `334/334.1`, `406.2`, `406.5`, `406.6`, `407/407.1`, `428.2`, `429.3`) —
under the usual threshold, output was accepted without a `diagnose_log.py` deep-dive.

Also: the Dedris (Sambhota→Unicode) converter and its other accumulated updates (see
2026-09-08 entry below) are now merged to `master` via PR #8 (`4adf2ab`); the
`dedris-converter` branch is deleted, both locally and on `origin`.

## 2026-09-08 — Dedris converter: abandoned statistical guessing, found real UDP tables, `e`/`f` done

Continuation of 2026-09-07's session. Short version: the statistical (frequency-rank matching)
approach described in the next log entry down was a dead end, and got replaced entirely by
using UDP's own real conversion tables — `KAMA-084-e.doc`/`f.doc` (the actual targets) are now
converted cleanly. See `DEDRIS_CONVERSION_PLAN.md`'s "RESOLVED — 2026-09-08" section for the
technical detail; this entry is the narrative.

**The vowel-table hand-review (from the prior session) turned out not to be the real
bottleneck.** The user filled in `workspace/fixes/kama-084-ef/review/dedris-vowa-review.docx`
by eye (comparing each keystroke rendered in the actual installed `Dedris-vowa` font glyph
against the trained guess — noted several raw keys collapse to the same Unicode vowel because
Dedris drew visually distinct glyph variants for the same vowel depending on the root
consonant). Transcribing those corrections into `build_dedris_map.py`'s `KNOWN_ENTRIES` and
retraining still produced garbled, non-real Tibetan on held-out validation — because the much
bigger `Dedris-a` consonant-stack table (80.8% of every keystroke in the corpus; `Dedris-vowa`
is only 15.6%) was still just a frequency-rank guess, and that guess wasn't good enough at
that scale even though individual high-confidence entries looked plausible in isolation.
(Also found and fixed a real bug in passing: `build_dedris_map.py`'s `apply_known_entries()`
was defined but never called from `main()`, so the hand-confirmed vowel corrections weren't
actually reaching the output table at all — now moot, see below.)

**Tried OCR-based glyph recognition next** (installed `tesseract` + `tesseract-lang` via
Homebrew, rendered individual Dedris keystrokes as images with the real installed fonts, ran
Tibetan-model OCR on them). Mixed results — got structural pieces right (e.g. correctly read a
subjoined consonant) but confused visually-similar base consonants, and was size-sensitive
(different image sizes gave different answers for the same glyph), since Tesseract's Tibetan
model expects normal text lines, not isolated jumbo single glyphs. Concluded it wasn't worth
pursuing further without much more engineering (e.g. closed-set image-similarity matching
against rendered Unicode candidates, rather than open-vocabulary OCR).

**What actually worked**: the user asked about running the real `udp.exe` (the tool this whole
converter was meant to replace) on the Mac directly. Homebrew's Wine casks (`wine-stable`,
`wine@staging`, `wine@devel`) are all currently disabled (blocked 2026-09-01, fail Gatekeeper).
[CrossOver](https://www.codeweavers.com/crossover)'s free trial worked instead — the user
installed `udp2302.exe` into a CrossOver bottle, then copied the installed program directory
out to `resources/fonts/UnicDocP/`. That directory turned out to contain one `.fuf` plain-text
file per font UDP converts (`Dedris-a.fuf`, `Dedris-vowa.fuf`, etc.) — **UDP's own real
keystroke→Unicode tables**, not something to reverse-engineer or guess. Spot-checked against
every entry the user had hand-confirmed the hard way and they matched exactly.

Wrote `build_dedris_map_from_fuf.py` to parse these directly into `resources/dedris-map.json`,
completely obsoleting the statistical approach. Deleted `build_dedris_map.py` and
`make_review_doc.py` (only existed to train/review the statistical guess) and stripped the
now-unused Unicode tokenizer out of `tibtexts/dedrismap.py`. Converting `KAMA-084-d.doc`
(held out) with the new table produced genuine, grammatical Tibetan for the first time all
session — it didn't textually match the real `d.docx` verbatim, but that's expected and
explains an earlier mystery: the raw `.doc` files and their converted `.docx` counterparts
were already known not to correspond 1:1 (the `.docx` set was evidently re-chunked by title
boundaries), so `d.doc`/`d.docx` are almost certainly just different texts within the volume,
not a mismatch.

Two more real bugs found and fixed while converting the actual `e`/`f` targets: (1) a `.fuf`
codepoints value of `FFFF` (seen once, on `Dedris-a`'s space keystroke) means "pass this
keystroke through unchanged," not "delete it" — misread as the latter at first, which silently
dropped the space that conventionally follows a shad (`།`) in these documents; (2) even after
fixing that, *every* space was being kept (including the typist's purely decorative spaces
between syllables), because the raw docs use the same space keystroke for both purposes.
Fixed with a post-processing rule in `convert_dedris.py`: keep a space only when it
immediately follows `།` or `༈`, drop it otherwise — spot-checked against the real
`KAMA-084-a.docx`, where 96%+ of actual spaces there follow one of those two marks.

**End state**: `KAMA-084-e.doc`/`f.doc` converted cleanly, no unresolved keystrokes, correct
shad-spacing, at `workspace/fixes/kama-084-ef/out/KAMA-084-{e,f}.docx` (gitignored, not in the
repo). `resources/fonts/` and `resources/old/` added to `.gitignore` and untracked from git
(third-party/legacy files, not meant to be redistributed in this repo) — `resources/fonts/`
specifically now holds `udp2302.exe` and the unpacked `UnicDocP/` directory needed to
regenerate `resources/dedris-map.json` from scratch on a new machine (see README for the
regeneration steps, since these files aren't in the repo). The user is handling milestone
insertion and THL-style conversion for `e`/`f` separately. New README section: "Converting
Dedris-Family Sambhota Files (Pure-Python, No Windows Needed)".

**Takeaway for next session**: when a from-scratch reverse-engineering effort (statistical
guessing, then OCR) is fighting hard for marginal accuracy gains, it's worth checking whether
the *original* proprietary tool can just be run directly (even via a compatibility layer like
CrossOver) before investing further in the from-scratch approach — the real tables were sitting
in a plain-text, trivially-parseable format the whole time, just inside a Windows install we
hadn't run yet.

## 2026-09-07 — Dedris (Sambhota) → Unicode converter: built, validated, needs vowel fixes

Built a pure-Python replacement for the Windows/`udp.exe` leg of the Sambhota
conversion pipeline, targeting the "Dedris" font family (Nitartha
International, 1999) used by `KAMA-084-{e,f}.doc` (not yet converted). Full
design doc, kept up to date with everything below:
[`DEDRIS_CONVERSION_PLAN.md`](DEDRIS_CONVERSION_PLAN.md) — **read its "STATUS"
section first when resuming this work**, it has the fullest detail.

**What's built and committed** (`a754dbd`, `dd5b13e`, `4f1ff22`):
- `tibtexts/fodtdoc.py` (`FodtDoc`) — extracts a per-character `(font_name,
  char)` stream from a legacy `.doc` via LibreOffice headless flat-ODT export
  (`soffice --headless --convert-to fodt`). Required because `textutil`/Word
  silently substitutes a generic font for anything not installed locally,
  destroying the font-switch signal the whole approach depends on. Fixed one
  real bug this session: the scratch LibreOffice profile/output dir must use
  **absolute paths**, or a bad `file://` URI makes `soffice` hang forever
  rather than error (only showed up converting a larger file).
- `tibtexts/dedrismap.py` (`DedrisMap`, `tokenize_unicode`) — the persisted
  lookup table (font/char → Unicode string) plus a regex tokenizer that
  segments already-Unicode Tibetan text into STACK/VOWEL/OTHER tokens
  comparable to a Dedris keystroke.
- `build_dedris_map.py` — trains the table. `convert_dedris.py` — applies it,
  marking unresolved keystrokes inline (`<<font:char>>`) rather than guessing.

**Major discovery that changed the approach mid-session**: the original plan
assumed `workspace/in/sambhota/KAMA-084-{a,b,c,d}.doc` (Sambhota originals)
line up 1:1 by letter with `workspace/in/KAMA-084-{a,b,c,d}.docx` (already
converted) — a ready-made parallel corpus for positional alignment. Measuring
actual character/tsek counts showed this is **false** (e.g. `-a.doc` has
~35,700 raw keystrokes vs. `-a.docx`'s ~114,000 Unicode chars — the converted
set was evidently re-chunked by text/title boundaries, not the typist's file
split), though the *aggregate* totals across the whole corpus line up well
(~8% expansion, right where real conversion should land). Pivoted to
**frequency-rank matching** instead (classic substitution-cipher approach):
match raw `(font, char)` keystroke counts against Unicode token counts by
rank/nearest-expected-count, anchored on tsek, rather than positionally
aligning specific documents.

**Encoding model correction** (from the user, who designed this font family):
a single Dedris keystroke represents a whole pre-rendered consonant stack (2+
Tibetan letters as one glyph), not one letter — so conversion is resolve-each-
keystroke-independently-then-concatenate, no generic base/subjoined/vowel
reordering assembler needed. Simpler than originally planned.

**Held-out validation result (train on Unicode={a,b,c}, convert held-out
`d.doc`, diff against real `d.docx`): the frequency-only table is not accurate
enough alone** — individual high-confidence entries looked like plausible
Tibetan consonant clusters (`སྐྱ`, `རྒྱ`, `སྦྱ`, etc. all correct), but the full
converted text came out garbled. Manually decoding a raw sample through the
table suggested consonant-stack entries are largely right, but `Dedris-vowa`
(vowel) entries are the weak point — small vocabulary (~29 keys) but lower
confidence, and a vowel appears in nearly every syllable so a few wrong
entries corrupt most of the output.

**Vowel corrections confirmed with the user this session** (also caught one
purely structural error myself: exactly 4 basic Tibetan vowels should occupy
the 4 highest-frequency `Dedris-vowa` keys, and the trained table only had 3
right):
- Key `'J'`: trained as literal space (wrong) → **confirmed: short-i, U+0F72
  (ི)**.
- Key `'R'`: trained as plain short-u (wrong) → **confirmed: long-u, achung +
  zhabkyu, U+0F71 U+0F75 (ཱུ, e.g. ཀཱུ)** — some vowel keys are
  achung-prefixed compounds, not bare single codepoints.
- Keys `'A'` (guessed plain-o) and `','` (guessed plain-e) — **not yet
  confirmed**; given the long-u pattern just found, check whether these are
  also achung-prefixed long forms rather than the plain short forms guessed.
- The other ~25 low-frequency `Dedris-vowa` entries haven't been reviewed at
  all.

**User feedback on review format (apply going forward)**: the terminal's
multiple-choice question UI garbles/overwrites itself when the choices
contain Tibetan text. For any future review-with-the-user step involving
Tibetan strings, **create an RTF or LibreOffice/Word document with a table**
(one column showing the Dedris key + current guess, one blank column for the
user to type the correct Tibetan into) instead of using inline chat questions
or the multiple-choice question tool.

**Next steps for a resumed session** (see the plan doc's STATUS section for
the fuller list): get the user's confirmation on the remaining `Dedris-vowa`
entries (ideally via the table-document format above, not chat); patch or
override the trained table with confirmed values; actually write the trained
table to the real `resources/dedris-map.json` (every run so far used `/tmp`
test paths — nothing has been written to that path for real yet); re-run the
held-out validation and this time compute an actual accuracy number
(`python-Levenshtein`-based, as originally planned — not implemented yet);
only then retrain on the full `a-d` set and convert `e`/`f`.

**Cleanup**: `workspace/in/sambhota-train/` and `workspace/in/train-unicode/`
(gitignored copies made for the held-out test) can be deleted; `/tmp/dedris-*`
paths used during testing are ephemeral and won't survive a restart.

## 2026-08-17 — ocrfolder finalized, SESSION_LOG.md added, clear_all.py covers stage/

Follow-on to the session below, same day.

- **`insert_milestones.py`**: `ocrfolder` settled on a relative path,
  `./tibetan_text_scripts/workspace/ocr`, matching the `workspace =
  './tibetan_text_scripts/workspace'` convention right above it (superseding
  the absolute-path version from the prior entry). Committed as `ff07857`.

- Added this file (`SESSION_LOG.md`) and pointed to it from `CLAUDE.md`, so a
  Claude session on another of the user's machines can pick up prior-session
  context. Committed as `8ad8b17`.

- **`clear_all.py`** only cleared `workspace/in` and `workspace/out`, missing
  `workspace/stage` — the directory `process_volume.py` uses to stage
  milestoned `*-pgd.txt` files between its two pipeline steps (see
  `CLAUDE.md`'s description of `process_volume.py`). A fresh-volume clear was
  leaving stale `stage/bak` files behind from the previous volume. Updated
  `delete_files_in`/`clear_all()` to also recurse into `stage`, and updated the
  docstring, confirmation prompt, and `CLAUDE.md`'s description to match.
  Verified with a live run (cleared 12 leftover files from vol-068's stage/bak).
  Committed as `2d4f54f`.

- All three pushed to `origin/master`.

## 2026-08-17 — Hidden page milestones, Jomolhari-ID font leak, ocrfolder path

Working volume: `kama-vol-068`, run via `process_volume.py` for the first time on
this machine (previously only run manually step-by-step / by Claude on another
computer).

- **`insert_milestones.py`**: updated the hard-coded `ocrfolder` path (see
  `CLAUDE.md` "Important quirks") from the original author's old machine
  (`/Users/ndg8f/...`) to this machine's actual path
  (`/Users/thangrove/Documents/thl/catalogs/tibetan_text_scripts/workspace/ocr`).
  Still a hard-coded absolute path — expect to redo this on any new machine.

- **Bug: page-number milestones (`[23]`) appeared missing from styled docx
  output.** Root cause was *not* in `insert_milestones.py` or
  `add_styles2docx.py` — both were correctly inserting `[pg][pg.line]` and
  applying the `Page Number Print Edition` / `Line Number Print` styles. The
  template's `Page Number Print Edition` character style had **hidden text**
  turned on (`font.hidden = True`), so Word just didn't display it. Fixed by
  clearing the hidden flag on that style in
  `resources/tibtext-styled-tpl-2023-09-26.docx` (all other formatting on the
  style, e.g. purple color, left untouched).

- **Bug: Tibetan text still rendered in Jomolhari-ID instead of Jomolhari**,
  even after a prior session's template edit that set the `Paragraph` style's
  `cs` (complex-script) font to Jomolhari. Root cause: `set_tib_font()` in
  `add_styles2docx.py` set `r.font.name = "Jomolhari"`, but python-docx's
  `Font.name` setter only writes `rFonts@ascii`/`@hAnsi` — never `@cs`. Word
  renders Tibetan from the complex-script (`cs`) font slot, so runs kept
  falling back to whatever `cs` was inherited (previously `Jomolhari-ID` from
  docDefaults/style). Fixed by explicitly setting `w:rFonts/@w:cs="Jomolhari"`
  on every run via direct XML manipulation, so it no longer depends on style
  inheritance.

- Regenerated `workspace/out/KAMA-068-*.docx` from the staged `-pgd.txt` files
  (in `workspace/stage/bak`, gitignored) using the fixed template/script and
  spot-verified both fixes in the actual run XML.

- Committed as `237f27c` (ocrfolder path) and `84a5531` (hidden style + font
  fix), pushed to `origin/master`.

**Takeaway for next session**: when a styled-docx output looks wrong (missing
element, wrong font), check whether the *template* or *script* is at fault
before assuming insertion logic is broken — both bugs this session were
template/styling issues, not the milestone-insertion logic itself. Also
remember that already-generated `.docx` files embed their own copy of the
template's styles at creation time, so fixing the template doesn't retroactively
fix docs already produced — they need regenerating.

## 2026-10-03 — Diagnosis: why vol 091 missed 100+ milestones (fix NOT yet implemented)

Log: `workspace/logs/kama-vol-091-2026-10-03_11-38.log` (110 "not found" warnings, no single
failure region per `diagnose_log.py`). User spot-checked e.g. `[266][266.1]` ("བདག་ཉིད་ལ་བཟང་བར",
Curr Doc KAMA-091-c): the text *is* in the doc, so these are search misses, not OCR/doc mismatches.

**Findings**
- For `[266.1]` the target sits ~300 chars *past the end* of the search chunk (chunk ends at
  `…ཉིད་དང`; target is ~4 refrain sentences later). Index had lagged behind after earlier misses
  (265.2, 265.3, 265.5) in a highly repetitive refrain passage.
- The Unicode text has combining marks U+0F37 (༷) and U+0F35 (༵) after nearly every syllable
  (~25% of chars in this passage, ~9% of KAMA-091-c). Two effects:
  1. They eat the fuzzy-match budget (`ldist=5`): `སེམས་གྱི་དེ་ཁོ་ན` vs `སེམས༷་ཀྱི༷་དེ༷་ཁོ༷་ན` costs
     4 mark insertions + 1 letter diff = 5, so matches barely succeed or fail.
  2. They make Unicode longer than OCR lines, but the chunk is sized `avg_ln_len(152) * factor`
     in raw chars, so it covers fewer real chars than intended -> window falls behind.

**Proposed fix (to implement next session)**
- In `tibtexts/univol.py` / `insert_milestones.find_insertion_point`: search a copy of the chunk
  with U+0F35/U+0F37 stripped, keeping an index map (stripped idx -> raw idx) so the milestone
  is still inserted at the correct raw position (`insert_milestone` already nudges to syllable
  boundaries). Size the window (`get_search_chunk`) in stripped characters, and consider
  advancing `self.index` on a miss. Then re-run vol 091 and compare missed count.
- Optional: tighten `ldist` once marks no longer consume it, to cut false matches in refrains.

**Unfinished**: a verification script (fuzzy-search every missed line in the stripped source doc
to classify misses as ahead-of-window / behind / no-hit) was still running when the session ended;
its results were never read. Scratch copy was in the session scratchpad (not saved).
Note: working tree has an uncommitted `insert_milestones.py` change (`ocrfolder` ->
`./tibetan_text_scripts/resources/ocr`).

## 2026-10-04 — Fix: search ignores combining marks U+0F35/U+0F37 (vol 091: 110 -> 32 misses)

Implemented the 2026-10-03 proposal. `UniVol.get_search_chunk` now builds the chunk from the raw
text with U+0F35/U+0F37 stripped, sizing the window in stripped chars (`avglnlen * factor`), and
keeps `chunk_map` (stripped idx -> raw offset). `find_insertion_point` converts the match start
via `UniVol.raw_offset`, so milestones still land at the right raw position. Re-ran vol 091
(`-v 91 -s 3 -c -d`): 32 misses (was 110). Remaining: a 4-milestone region at [155.1]-[155.4]
(KAMA-091-b, scan 157.1) per `diagnose_log.py`, plus scattered misses. Not done: advancing
`index` on a miss, tightening `ldist`.

## 2026-10-11 — Graceful exit when `in/` has no chunk files (vol 122)

`process_volume.py -v 122 --threshold 50 -a -m -- -s 7` crashed with `AttributeError: 'NoneType'
object has no attribute 'filename'` in `insert_milestones.do_insertions`. Cause: the
`KAMA-122-*.docx` files were in `workspace/` rather than `workspace/in/`, so `get_next_unidoc()`
returned `None`. Now `do_insertions` detects that, prints/logs a clear message, deletes the empty
`-missed-ms.log`, and exits 1 (which `process_volume.py` treats as a failed insert step). Compiles;
not re-run against vol 122.

## 2026-11-21 — Kama vol 133 fixes; vol 027 diagnosis and pagination from borrowed BDRC scans (in progress)

- **Vol 133:** the OCR for printed p.483 (scan 486) was a copy of p.482's text; re-OCRed the scan (cropped
  to the text block, tesseract bod). KAMA-133-f.docx was missing a passage at 504.6–505.2 (the user added it)
  and its afterword is a revised text: a sentence was moved from 516.3–5 to 519.3. Edited the docx to match
  the print. The user confirmed the run then worked. OCR headers from 0371 on are one higher than the scan
  filenames (scan `out_0370a.tif` = printed 366).
- **Vol 027:** the Word docs are real vol 027 (one text, འདུས་པ་མདོའི་དབང་ཆོག་རིན་ཆེན་ཕྲེང་བ, 371 ff. per
  the vol 133 catalog). The local scans/OCR labelled 027 are **vol 017** (title page བཅུ་བདུན་པ, edge stamp
  KAMA017; the OCR is the vol-017 OCR with its label changed). The real scans are archive.org
  bdrc-W1PD100944-26, a restricted lending item that can't be downloaded. With the user's agreement, I'm
  reading line starts from the borrowed viewer (no images kept) and cutting the Word doc text at those points.
  Pages 2–53 done; resume at p.54. Method, scripts and status are in
  `workspace/vol027-align/NOTES.md` (gitignored folder, this machine only).

## 2026-12-20 — BDRC OCR conversion (vols 027, 129), `-ns` matching, vol 001 re-milestoned

- **New `convert_bdrc_ocr.py`.** BDRC's OCR (run on a PDF of the scans) marks pages `--- Page N ---`. The
  script writes a copy in the standard `tbocrtifs/kama-vol-NNN/out_NNNN.tif` format: header = PDF page,
  blank line before each header, empty headers for pages BDRC skipped. `-l <page>` drops the back matter's
  text (keeps headers). The input is never modified.
- **New `insert_milestones.py -ns/--nospace`** (opt-in; `OCRVol(nospace=)`, `UniVol(nospace=)`). BDRC OCR has
  no space after a shad and writes `༎`/`༴` where the docs have `། །`/`༴ `, so most fragments with
  punctuation went over the fuzzy distance. `-ns` drops spaces on both sides (UniVol adds ' ' to
  `search_ignore`, so `chunk_map` keeps raw offsets right) and maps the OCR shad variants. Vol 027 went from
  2533 misses to 9. It also helped the old vol 001 OCR (2670 → 46).
- **Vol 027 (done):** the borrowed-viewer method was abandoned. `convert_bdrc_ocr.py -v 27 <bdrc> -l 752`,
  then `process_volume.py -v 27 -a -m -- -s 11 -br 425,639 -ns -c` → 9 misses. Each doc ends in a long `྅`
  run, so a doc switch can fail when the last line start is >100 chars from the end: d→e needed
  `-br 425`. e→f switched on its own, so `-br 533` was wrong (it forced a second switch). Removing the back
  matter changed the average OCR line length (138→145), which shifts the skip jumps, so a fragile stretch can
  flip from recovering to drifting.
- **Vol 129:** converted (`-l 464`, `-s 11`, checked at every catalog text start and end). Docs are in
  `Kama/WordDocs/kama-v129/`. Not yet run.
- **Vol 001:** the scans, OCR and catalog are one edition (printed = scan − 172; vol TOC at scans 171–176
  between pp. 4 and 5). The Word docs lack catalog texts 23–25 (pp. 190.5–200.4). The old paged docs were
  +1 off from p.5 (scan 172 has no OCR header, so the 171–176 skip only skipped 5) and drifted at p.191.
  Rebuilt `resources/ocr/kama-vol-001.txt` with headers numbered by printed page (front matter/TOC dropped,
  text of 190.6 and 191–200 removed), then ran `process_volume.py -v 1 --threshold 50 -a -m -- -s 1 -ns`
  → 4412 milestones, 46 missed. The new paged docs replaced `Kama/WordDocs/Paged/Kama-v001/` (old ones in
  `old-pgd-2026-12-20/`). Write-up: `Kama/Kama-vol-001-sources.odt`.

## 2026-12-21 — Vol 001: texts 23–25 added, p. 202 milestones corrected

- **Texts 23–25** (pp. 190.5–200.4), missing from the Word docs, were transcribed from scans 362–372 (OCR corrected
  against the page images), approved by Than, and merged into `Kama/WordDocs/Paged/Kama-v001/KAMA-001-b-pgd.docx`
  after `མངྒ་ལཾ།། །།` in 190.5. The standalone copy is `KAMA-001-b-texts23-25-DRAFT.docx` in the same folder.
- **p. 202:** its 5 line milestones were misplaced because the OCR of scan 374 lost the left side of the page. Re-set
  by hand from the scan.
- Backup of doc b before both changes: `Kama-v001/old-pgd-2026-12-21/`.
- **Caution:** the unpaged `workspace/in/KAMA-001-b.docx` and the run file `resources/ocr/kama-vol-001.txt` still lack
  texts 23–25, so re-running vol 001 would drop them. Edit the paged doc instead.

## 2026-12-21 — Vol 001: the 46 missed milestones resolved

All seven paged docs (`Kama/WordDocs/Paged/Kama-v001/KAMA-001-a…g-pgd.docx`) corrected against the scans. Only
milestones changed; the wording is identical. Backups: `old-pgd-2026-12-21/before-46-misses/`.

- Many "misses" were phantom OCR lines, so those pages were renumbered: 7, 12, 70, 144, 168, 176, 320, 406, 687.
- Pages with no usable OCR, not in the miss log, now marked: 395, 407, 445, 796.
- Misplaced neighbours moved: 396, 397, 408, 446, 447, 797; also 4, 84, 94, 213, 282, 286, 704, 766 (found by audit).
- Chart pages 407, 408, 470–473 carry only `[p][p.1]`, because the docs list the cells in a different order from the print lines.
- p. 139 (title page): its title line was missing from doc b; added from scan 311 (backup: `old-pgd-2026-12-21/before-p139-title/`).
- Blank versos, correctly unmarked: 8, 38, 96, 100, 120, 124, 206, 248, 474, 552, 794.
- `kama-vol-001-missed-ms.log` is now out of date. Do not re-run insert_milestones/process_volume on vol 001.

## 2026-12-21 — Vol 129 milestoned (0 misses); vol 001 on Teams

- **Vol 001:** Than uploaded the final files to Teams.
- **Vol 129 (done):** `process_volume.py -v 129 -n -- -s 11 -ns -c -br 273` → 2690 line milestones, 0 missed. Printed =
  PDF page − 10; a = 1–160, b = 161–271, c = 273–454; p. 272 blank. Output and ReadMe: `Kama/WordDocs/Paged/Kama-v129/`.
- `resources/ocr/kama-vol-129.txt` was corrected by hand first (`Kama/ocr/` originals untouched): junk first line removed
  on printed pp. 33, 57, 145, 369, 377; garbled last lines re-entered from the scans on 173, 271, 275. Re-converting the
  BDRC file would lose this.
- Nine milestones on an earlier similar phrase were moved in the `*-pgd.txt` files before styling: 44.6, 61.5, 66.3, 71.4,
  117.6, 311.6, 345.1, 431.3, 442.6. A zero miss count does not show these; compare line starts and lengths with the OCR.
- `-c` asks for confirmation and accepts only a capital `Y`; without a terminal it hangs, so pipe in `printf 'Y\n'`.
- The vol 001 workspace files were moved to `workspace/z-done/kama-001-workspace-2026-12-20/`.
