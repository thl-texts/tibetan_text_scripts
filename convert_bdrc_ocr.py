"""
Convert a BDRC OCR text export to the OCR volume format that insert_milestones.py reads.

BDRC's OCR (run on a PDF of the scans) marks each PDF page with a line like
    --- Page 9 ---
and keeps the scan's line breaks. insert_milestones.py / OCRVol expect one header per scan image:
    tbocrtifs/kama-vol-027/out_0009.tif
This writes a converted copy (the input is never modified), numbering headers by PDF page, and
adds an empty header for any page BDRC left out (blank pages) so the numbering stays contiguous.

Milestone page 1 is then the PDF page of printed page 1: pass that as insert_milestones' -s.

Usage:
    python convert_bdrc_ocr.py -v 27 /path/to/Kama-v027-....txt
    python convert_bdrc_ocr.py -v 27 in.txt -o out.txt -f
    python convert_bdrc_ocr.py -v 27 in.txt -l 752 -f     # drop back matter after PDF page 752
"""
import argparse
import os
import re
import sys

PAGE_RE = re.compile(r'^\s*---\s*Page\s+(\d+)\s*---\s*$')
DEFAULT_OCR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'ocr')


def convert(lines, volnum, pad=4, last_page=None):
    """Return (output lines, pages seen, pages filled in)."""
    vol = 'kama-vol-{:03d}'.format(volnum)
    header = lambda n: 'tbocrtifs/{}/out_{:0{}d}.tif'.format(vol, n, pad)
    out, seen, filled = [], [], []
    last = 0

    def add_header(n):
        # A blank line before each header (except at the top), for readability; OCRVol skips blank lines
        if out and out[-1].strip():
            out.append('')
        out.append(header(n))

    for ln in lines:
        m = PAGE_RE.match(ln)
        if not m:
            if last_page and last > last_page:
                continue  # drop text after the last text page (e.g. publisher's back matter)
            if last == 0 and ln.strip():
                raise ValueError('Text found before the first "--- Page N ---" marker: ' + ln.strip()[:60])
            out.append(ln.rstrip('\n'))
            continue
        n = int(m.group(1))
        if n <= last:
            raise ValueError('Page {} follows page {}: markers must increase'.format(n, last))
        for missing in range(last + 1, n):
            add_header(missing)
            filled.append(missing)
        add_header(n)
        seen.append(n)
        last = n
    return out, seen, filled


def main():
    ap = argparse.ArgumentParser(description='Convert BDRC "--- Page N ---" OCR to tbocrtifs headers.')
    ap.add_argument('infile', help='BDRC OCR text file (read only)')
    ap.add_argument('-v', '--vol', type=int, required=True, help='Kama volume number, e.g. 27')
    ap.add_argument('-o', '--out', help='Output path (default: resources/ocr/kama-vol-NNN.txt)')
    ap.add_argument('-l', '--last', type=int,
                    help="Last PDF page whose text to keep; later pages get empty headers. Use it to drop "
                         "back matter (e.g. the publisher's end pages) that isn't in the Word docs")
    ap.add_argument('-f', '--force', action='store_true', help='Overwrite the output if it exists')
    args = ap.parse_args()

    outpath = args.out or os.path.join(DEFAULT_OCR_DIR, 'kama-vol-{:03d}.txt'.format(args.vol))
    if os.path.abspath(outpath) == os.path.abspath(args.infile):
        sys.exit('Output would overwrite the input file.')
    if os.path.exists(outpath) and not args.force:
        sys.exit('{} exists; use -f to overwrite.'.format(outpath))

    with open(args.infile, encoding='utf-8') as fin:
        out, seen, filled = convert(fin.readlines(), args.vol, last_page=args.last)
    if not seen:
        sys.exit('No "--- Page N ---" markers found.')
    with open(outpath, 'w', encoding='utf-8') as fout:
        fout.write('\n'.join(out) + '\n')

    print('Wrote {}'.format(outpath))
    print('Pages: {} with text markers, 1-{} in all'.format(len(seen), seen[-1]))
    if args.last:
        print('Text dropped after PDF page {} (headers kept)'.format(args.last))
    print('Empty headers added for pages missing from the BDRC file: {}'.format(filled or 'none'))


if __name__ == '__main__':
    main()
