# Tibetan Text Scripts
Various scripts manipulating Tibetan Texts, including scripts to:

1. Convert Word Files in Sambhota fonts to Unicode (Windows and Mac)
2. Insert milestones in Sambhota converted files based on OCR
2. Add THL Styles to a Word Doc with options to apply styles to annotations and/or milestons
3. Convert between txt, rtf, and docx files (on Mac)
4. Split a volume into texts

This was developed originally as Sambhota Conversion Scripts for the Peltsek Kama files that were in Sambhota font, but 
in the process of developing another set of scripts InsertMilestones in the repo by the same name at 
https://github.com/thl-texts/insert-milestones.git, it was decided to merge those scripts here and create a general 
Tibetan Text Scripts repo.

* **Developer:** Than Grove
* **Creation Date:** July 31, 2019

## Installation 
As detailed in the next section, the Sambhota conversion method uses both a Mac OS 10 and Windows 10 environment. The main 
conversion script is a Python script run on the Mac. It was written for Python 3 and only uses two additional packages:

* lxml
* python-doc

A `requirements.txt` file has been included so one can set up a virtual environment. This is done through the following 
steps:

1. Install Python on your Mac using Homebrew with `brew install python3` (Note: if you don't have Homebrew 
installed, look to [its installation page](https://docs.brew.sh/Installation)). This will also install `pip`
2. In a terminal window navigate into this repos directory on your Mac machine
3. Type `python -m virtualenv venv`
4. Type `source venv/bin/activate`
5. Type `pip install -r requirements.txt`

*Note:* To get out of the virtual environment, either close the terminal or type `deactivate`

## Inserting Milestones into Chunked Texts Based on OCR (Kama)

This is the process to take chunked texts of a Kama volume and insert the milestones. 
1. Copy volume chunked files into the workspace\in folder
2. Run `insert_milestones.py -v 96 -s 8` where `-v` is the volume number and `-s` is the page that the volume starts on, 
skipping introductory TOC etc., i.e., the first page of first text.
3. Run `add_styles2docx.py -i workspace/out -a -m` 

Other options include:
* `-b` (blank pages skipped in scan so scan image number doesn't count them), 
* `-br` (pages which represent a new file to force a break when script not working properly),

  For both options, give *printed* page numbers (the milestone numbers they should come out
  as), not scan numbers. With `-b 98`, when the count reaches 98 the script writes an empty
  `[98]` and numbers that scan as 99, and every page after it is shifted up one too. List every
  missing page, comma-separated, in order. See "Page numbers drift: missing scans" below for how
  to find them.
* `-c` Clear files from in and out folders and copy in new raw chunk files for the volume in question, 
* `-d` turn on debugging.

### Running both steps at once with `process_volume.py`

`process_volume.py` runs the two steps above (insert milestones, then add styles) as a single
command, with a safety gate in between. It runs `insert_milestones.py`, reads how many
milestones were *not* inserted from the run's `workspace/logs/kama-vol-NNN-missed-ms.log`, and
only proceeds to styling if that count is at or below a threshold you set. If too many were
missed, it stops so you can fix the volume and rerun — without producing styled docs you'd just
throw away. When it stops, it also prints a diagnosis of *where* the run started consistently
missing (see "Diagnosing a failed run" below), so you know where to look.

As before, first copy the volume's chunked files into `workspace/in`. Then run, for example:

```
python process_volume.py -v 66 --threshold 25 -a -m -- -s 5
```

This processes volume 66 (starting on scan page 5), proceeds to styling only if 25 or fewer
milestones were missed, and applies the annotation (`-a`) and milestone (`-m`) styles.

The arguments split into two groups:

* **Owned by `process_volume.py`** (before the `--`):
    * `-v` the volume number (also passed on to `insert_milestones.py`),
    * `--threshold` the maximum number of missed milestones that still allows styling to
      proceed (default `50`),
    * `-a`, `-m`, `-t` the styling options handed to `add_styles2docx.py` (annotations,
      milestones, metadata table — same as running that script directly),
    * `-n` / `--dry-run` run the milestone insertion and report the missed count, but stop
      before staging and styling. Useful as a first pass to check a volume.
* **Forwarded to `insert_milestones.py`** (everything after the `--`): the milestone
  arguments such as `-s` (start page), `-b`, `-br`, `-c`, `-d`. Do **not** put `-v` here;
  `process_volume.py` supplies it. For example, `-- -s 5 -b 12,13`.

**What it does with the files.** Rather than reusing `workspace/in`, the script copies the
milestoned `*-pgd.txt` files into a separate `workspace/stage` folder and runs styling from
there. This keeps `workspace/in/bak` — the original Word docs that `insert_milestones.py` backs
up — untouched, so they remain a clean restore set if you need to rerun. The `*-pgd.txt` files
are also copied to `workspace/out/bak` for safekeeping and then removed from the top level of
`workspace/out`, so when the run finishes only the final styled `*-pgd.docx` documents are left
at the top of `workspace/out`.

If you prefer to run and check each step by hand, the two scripts above still work exactly as
before; `process_volume.py` is just a convenience wrapper around them.

### Page numbers drift: missing scans

If a volume's milestones start out right but end up one or more pages too low, a page is
usually missing from the scans. Most often it's the **blank back of a text's last page**,
between a short end-of-text page and the next text's one-line title page. Occasionally it's a
real page of text, or a scan is a duplicate of some other page.

To find where:

* **Printed page numbers.** Each scan has its printed page number in the right margin. OCR it
  with `tesseract` and see where `printed − scan` changes:

  ```
  magick out_0600.tif -gravity East -crop 2%x100%+0+0 +repage -rotate 90 x.png
  tesseract x.png - --psm 7 -c tessedit_char_whitelist=0123456789
  ```
* **The ༄༅ mark.** In the OCR volume, ༄༅ starts each odd printed page. Look for where it moves
  from even-numbered to odd-numbered scans.

Then either give the missing page numbers to `-b` and rerun (best), or shift the finished
docs with `adjust_pg_nums.py -d 1 -s <first wrong page>`, once per gap and in order. A
duplicated or wrong scan should be removed from both the scans and the OCR, with later headers
lowered by one, before running. Otherwise the matcher loses its place there.

### Diagnosing a failed run with `diagnose_log.py`

When a volume comes back with thousands of missed milestones, it is almost always because the
fuzzy matcher drifted off a single bad line and then could not re-anchor — once it loses its
place it keeps failing for the rest of the document, so one bad spot cascades into the whole
remainder of the volume. `diagnose_log.py` reads the run log and pinpoints that spot.

`process_volume.py` runs it for you whenever a run goes over `--threshold`, but you can also run
it by hand against any run log:

```
python diagnose_log.py -v 67
```

(or pass a specific log file path instead of `-v`). It reports the first miss it saw (the
"first symptom"), then the start of the largest sustained run of misses — the milestone page
number, the OCR scan page, the Word doc involved, the OCR line it was trying to place, the spot
in the Unicode document where it was stuck, and the last milestone it placed correctly before
the drift. Together these tell you which page of which document to compare against the OCR. The
script only reads the log; it never changes it.

### Fixing OCR page numbers with `renumber_ocr_pages.py`

The most common cause of a sudden cascade of misses is the OCR itself: a scan went missing, got
repeated, or landed out of order, so the page numbers in the OCR no longer line up with the text
(milestone numbers are derived from the OCR page numbers, so once they slip, everything after
drifts). The OCR is plain text where each page starts with a header line such as
`tbocrtifs/kama_vol_067/out_0071.tif`.

To fix it, hand-edit the affected stretch in the OCR file: splice in any missing page's text and
mark each inserted page with a placeholder header (`first page`, `second page`, …), and delete
any repeated page. Then renumber every header from the last known-good page through to the end:

```
python renumber_ocr_pages.py kama-vol-067.txt
```

This rewrites both the real `out_NNNN.tif` headers and the placeholder markers into one clean,
contiguous sequence, copying the path prefix and zero-padding from the first real header in the
file. By default it starts from the first header's own number; use `-s` to set a different start,
`-m "marker text"` to recognise other placeholder lines, and `-n` for a dry run that just reports
the changes. It reads the input read-only and writes a `-fixed` copy alongside it; paste the
corrected stretch back into the main OCR volume, then rerun `process_volume.py` (forward `-c` to
`insert_milestones.py` to restore the original Word docs from `workspace/in/bak` and reconvert).

### Shifting a range of OCR page numbers with `adjust_ocr_pgnums.py`

`renumber_ocr_pages.py` throws the old numbers away and stamps a fresh contiguous sequence, which
is what you want after a messy hand-edit. When the fix is simpler — a single splice or deletion
upstream has left **every** header from some page on off by a constant amount — you often just want
to slide a range up or down without renumbering the whole file. `adjust_ocr_pgnums.py` does that:

```
python adjust_ocr_pgnums.py -v 67 -d 1 -s 601        # +1 to out_0601.tif through the end
python adjust_ocr_pgnums.py -v 67 -d -2 -s 601 -e 650 # -2 to out_0601.tif .. out_0650.tif
python adjust_ocr_pgnums.py -v 67 -d 1 -s 601 -n      # dry run, just report the changes
```

It builds the file name from the volume number (`-v 67` → `kama-vol-067.txt`) and finds it in the
OCR directory (`-p` overrides the default). `-d/--delta` is the amount to add (negative to
subtract). The `-s`/`-e` range is matched against the headers' **existing** image numbers, so
`-s 601` means "start at the header currently numbered `out_0601.tif`"; omit `-s` to begin at the
first page and `-e` to run through the last. It backs the volume up to a `-bak` copy (timestamped
if one already exists) before editing in place, dry-runs with `-n`, and warns if the shift would
leave two headers with the same number (a sign the range boundary overlaps pages it shouldn't).
This is the OCR-header counterpart of `adjust_pg_nums.py`, which shifts the `[p.l]` milestones
inside an already-styled Word doc.

When you splice a missing page in, give it a **non-numeric placeholder header** like
`tbocrtifs/kama_vol_067/out_XXXX.tif` instead of a real number. The shift ignores any header whose
number part isn't all digits, so an unbounded `-s 360` slides everything from 360 to the end up by
one *without* disturbing the placeholder — no `-e` needed to protect it. The script reports the
ignored placeholder as a reminder; once the surrounding pages are renumbered, rename the
placeholder by hand to the number that now fits the gap.

## Overall Process for Conversion of Sambhota Files

The conversion process is a multi-stepped process that requires both a Mac and a Windows machine to proceed 
most efficiently. I did it by using Virtual Box to create a virtual Windows 10 machine on my Mac and shared 
the files between the virtual Windows machine and my Mac through UVA Box, but other ways to transfer files 
are also possible. When you just want to convert the individual files into templated Word docs with the same 
name, then the steps in the process are:

1. Download the original Word .doc files to the `in` folder here on Mac
2. Run `doc2rtf.sh in out` - this converts the .doc files to .rtf and puts in the `out` folder
3. Transfer to Windows machine (Upload to UVA Box and then download to Windows Virtual machine), putting them 
in the `in` folder
4. Run the batch script `convertSamRTF.bat`. This will use UDP (Unicode Data Processor, downloadable from
[https://leighb.com/udp/](https://leighb.com/udp/); installed by default at `c:\unicdocp\udp.exe`, which is
the path `convertSamRTF.bat` expects) to convert the Sambhota files to Unicode and will put the converted
Unicode files in the `out` folder
    * Make sure that in UDP Advance settings you click the box "Put smaller font between « and »"
5. Transfer the unicode RTF files to the `in` folder on the Mac machine
6. Run the `rtf2docx.sh in out` script, which converts the files to `.docx` format and puts them in the `out` folder. 
Put the `.docx` files in the `in` folder.
7. Run the python script `add_styles2docx.py`. This will convert all documents in the `in` folder and put them in the 
`out` folder

The converted `.docx` files will then be in the `out` folder

The Python script will convert each document into Unicode .docx file with all paragraphs as Paragraph style 
but with the text between the « and » marked up as Annotations style. A metadata table will be placed at the top 
of the document.

The document template used is in the `resources` folder. It is `tibtext-styled-tpl.docx`.

## Converting Dedris-Family Sambhota Files (Pure-Python, No Windows Needed)

The "Overall Process" above needs a Windows machine to run `udp.exe`. For files in the
**Dedris** font family (Nitartha International, 1999 — `Dedris-a`, `Dedris-vowa`, etc., used
for the Peltsek Kama collection), there is a pure-Python alternative that runs entirely on the
Mac: `convert_dedris.py`, using a keystroke→Unicode lookup table at `resources/dedris-map.json`.

**Where the lookup table comes from.** It is *not* a guess — it's built directly from UDP's own
real conversion tables. UDP (the same `udp.exe` tool from
[https://leighb.com/udp/](https://leighb.com/udp/)) installs one plain-text `.fuf` file per
font it knows how to convert (`Dedris-a.fuf`, `Dedris-vowa.fuf`, etc.), each mapping every
keystroke to the Unicode codepoint(s) it should produce. `build_dedris_map_from_fuf.py` parses
those `.fuf` files into `resources/dedris-map.json`. `resources/fonts/` (which holds both the
`.fuf` source files and the Dedris `.ttf` font files themselves) is gitignored, since these are
third-party files, not something to redistribute in this repo — `resources/dedris-map.json`
(the JSON built from them) is what's actually checked in and used at conversion time.

To regenerate `resources/dedris-map.json` from scratch on a new machine (only needed if it's
missing, or a different/updated version of UDP becomes available):

1. Get `udp2302.exe` from [https://leighb.com/udp/](https://leighb.com/udp/).
2. Install and run it somewhere that can execute Windows binaries — on this Mac that means
   [CrossOver](https://www.codeweavers.com/crossover) (a free 14-day trial is enough): install
   `udp2302.exe` into a new CrossOver bottle, which unpacks the full UDP program directory
   (fonts, `.fuf` tables, etc.) into that bottle's `Program Files` equivalent.
3. Copy that installed folder out of the bottle onto the Mac filesystem, e.g. to
   `resources/fonts/UnicDocP/`.
4. Run:
   ```
   python build_dedris_map_from_fuf.py --fuf-dir resources/fonts/UnicDocP -o resources/dedris-map.json
   ```

**Converting files.** Once `resources/dedris-map.json` exists, convert Dedris-encoded `.doc`
files with:
```
python convert_dedris.py -w <workspace> KAMA-084-e.doc KAMA-084-f.doc
```
- `-w/--workspace` sets the workspace root (default: `./workspace`); input `.doc` files are
  read from wherever you point the positional arguments (a path or glob), independent of that
  workspace.
- `-o/--outdir` sets where the converted `.docx` files go (default: `<workspace>/out`).
- `--map` overrides which lookup table to use (default: `resources/dedris-map.json`).
- Output feeds directly into `add_styles2docx.py` / `insert_milestones.py`, same as the
  Windows/`udp.exe` pipeline's `.docx` output.

Requires LibreOffice installed locally (`/Applications/LibreOffice.app`) — conversion shells
out to `soffice --headless` to extract per-character font info from the legacy `.doc`, since
`textutil`/Word silently substitute a generic font for anything not installed, which destroys
the font-switch signal the whole approach depends on (see `tibtexts/fodtdoc.py`).

Any keystroke with no entry in the table (rare — only encountered for very obscure Dedris
sub-fonts) is left as an inline `<<font:char>>` marker and logged under `workspace/logs/`,
rather than guessed, so a human proofreader has an exact, greppable list of spots to check
before the file is considered final.

See `DEDRIS_CONVERSION_PLAN.md` for the fuller design history, including an earlier
statistical (frequency-matching) approach that was tried and abandoned before the `.fuf`
ground-truth tables were found.

## Adding THL Styles to Texts
The script add_styles2docx.py will take all the .docx files in the /in folder and add the THL styles to them, producing 
new documents in the out folder. When this script is run, it gives you three options. You can choose 1. whether or not 
to add the metadata table and basic headers to the resulting Word doc (this is primarily for individual texts not volumes), 
2. whether or not to convert text surrounded by << and >> into annotations by removing those markers and applying the 
Word style, and 3. whether or not to apply the styles to the page and line milestones in the doc with the format 
"[23.4]".

## Spliting into Texts
Sometimes the Sambhota texts received are volumes or volume "chunks" that need to be broken up into individual texts. 
For the Kama I wrote a script that did this, which may work for other collections. This script is `split_into_texts.py`
All documents to be processed should be put in the `in` folder and the results will go in the `out` folder. There are 
two global variables of note. `filefilterstr` is the file name prefix for the files to process in the IN folder, 
assuming they all begin with the same string such as "KAMA". `text_break_string` is the string used to split the chunks
into texts. This is the universal string that separates two texts in a document. For the KAMA it was '༄༅'. Further 
modifications will need to be done to break on the 'བཞུགས་སོ།' since the line just before will also need to be included in 
the subsequent text. This has not yet been implemented. (Update: This method is problematic creating too many false breaks 
and/or missing real breaks. Better to change or add a script to break up based on cataloging data once the milestones 
have been inserted.)

**NOTE**: It is _important_ that the styles be up-to-date. Download the latest Word doc template with THL Styles
from [this Google Docs link](https://drive.google.com/open?id=1e5BL8fZym-YnbQTyN-qpWDu5nbqqn98i) (It is in the folder
Toolbox for Tibetan Library > Tibetan Text Work > 
[Inputting & Editing Tibetan Texts](https://drive.google.com/open?id=1ey66coelDLu-Mo2YcZIxfyy1kX0a1xGX)). Then open a new 
document with that template, paste in the metadata table from the old one, and replace the old one at `resources\tibtext-styled-tpl.docx`

**Comments**: 
* Some scripts such as `rtf2txt.sh` are residual from previous attempts. They are not used in the conversion but I have 
left them in the repo in case they are useful in the future.
