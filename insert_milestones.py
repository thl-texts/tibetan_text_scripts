"""
A script to insert milestones into Unicode volumes of Kama Gyeba converted from Sambhota by matching lines with the
OCR volumes read in by Zach. Using fuzzy search it finds the line breaks as delineated in the OCR within the converted
Sambhota files. It uses two custom classes: OCRVol and UniVol

Date: 9/5/2019
"""
from tibtexts.ocrvol import OCRVol
from tibtexts.univol import UniVol
from fuzzysearch import find_near_matches, Match
from os import getcwd, listdir, remove, system, mkdir, remove
from os.path import basename, join, exists, splitext, isfile, isdir
from glob import glob
import shutil
import datetime
import logging
import argparse

debugon = False
nospace = False  # -ns: compare OCR and doc text without spaces (BDRC OCR)
debugpgst = 0
unidocs = []
avg_ln_len = 0
pgs_to_skip = list()
workspace = './tibetan_text_scripts/workspace'
ocrfolder = './tibetan_text_scripts/resources/ocr'


def delete_files_in(dirpath, recurse=False):
    '''
    Remove the (non-hidden) files in dirpath. If recurse is True, also remove files in its subfolders.
    Missing folders are silently skipped.
    :param dirpath: str
    :param recurse: bool
    :return: int Count of files removed
    '''
    if not exists(dirpath):
        return 0
    count = 0
    for f in listdir(dirpath):
        fpath = join(dirpath, f)
        if isfile(fpath):
            if not f.startswith('.'):
                remove(fpath)
                count += 1
        elif recurse and isdir(fpath):
            count += delete_files_in(fpath, recurse=True)
    return count


def clear_files():
    '''
    Reset the workspace to rerun the script: clear workspace/out, clear workspace/in/temp and the
    top level of workspace/in, then restore the original Word docs from workspace/in/bak back into
    workspace/in. (To delete everything, bak included, use the standalone clear_all.py script.)
    :return: None
    '''
    indir = join(workspace, 'in')
    outdir = join(workspace, 'out')

    resp = input("Reset workspace to rerun? This clears workspace/out, workspace/in/temp and the top \n"
                 "level of workspace/in, then restores originals from workspace/in/bak (Y/n)? ")
    if resp != 'Y':
        print("Aborted.")
        return

    # Clear output and the working/temp files, but leave workspace/in/bak (the originals) intact
    delete_files_in(outdir, recurse=True)
    delete_files_in(join(indir, 'temp'))
    delete_files_in(indir)  # top level only

    # Restore the original Word docs from bak into in to get ready for a fresh run
    bakdir = join(indir, 'bak')
    if not exists(bakdir):
        print("No bak folder at {}; nothing to restore.".format(bakdir))
        return
    restored = 0
    for f in listdir(bakdir):
        fpath = join(bakdir, f)
        if isfile(fpath) and not f.startswith('.'):
            shutil.copy(fpath, join(indir, f))
            restored += 1
    print("Restored {} original file(s) from bak. Ready to rerun.".format(restored))


def set_unidocs(pth):
    '''
    If files in the In folder are Word docx, then convert them to .txt files

    :param pth:
    :return: List of txt Files to which to add milestones
    '''
    global unidocs
    isok = False
    bakfld = join(pth, 'bak')
    tmpfld = join(pth, 'temp')
    for f in listdir(pth):
        if not f.startswith('.'):
            if f.endswith('.docx'):
                if not exists(bakfld):
                    mkdir(bakfld)
                if not exists(tmpfld):
                    mkdir(tmpfld)
                filepth = join(pth, f)
                tmppth = join(tmpfld, f)
                shutil.copy(filepth, tmppth)
                cmd = 'textutil -convert txt -output "{}" "{}"'.format(filepth.replace('.docx', '.txt'), filepth)
                system(cmd)
                shutil.move(filepth, join(bakfld, f))
    fileslist = [f for f in listdir(pth) if f.endswith('.txt')]
    fileslist.sort()
    unidocs = [join(pth, f) for f in fileslist]


def get_next_unidoc():
    global unidocs, avg_ln_len, nospace
    if len(unidocs) == 0:
        return None
    udoc = unidocs.pop(0)
    print("\nDoing {}".format(udoc))
    return UniVol(udoc, avg_ln_len, nospace=nospace)


def find_insertion_point(doc, linebeg, lines_skipped):
    '''
    Find the index for the beginning of the line in the current unicode document, where the milestone should be
    inserted
    :param doc: UniVol
        The Unicode document wrapped in the custom class UniVol
    :param linebeg: str
        The fragment from the beginning of the line from the OCR volume
    :param lines_skipped: int
        Count of lines skipped in previous iteraction for determining the chunk
    :return: int
        The index in the current chunk where the milestone should be inserted. The index of the beginning of the chunk
        is added later to get the absolute index where the mileston is to be inserted.
    '''
    global debugon
    ldist = 5
    chunk = doc.get_search_chunk(skipped=lines_skipped)
    tries = 0
    insind = False
    while tries < 3:
        tries += 1
        if debugon:
            logging.debug("Try {} Looking for: {}".format(tries, linebeg))
            logging.debug("In: {} (ind: {})".format(chunk, doc.index))
            if lines_skipped > 0:
                logging.debug("Lines skipped: {}".format(lines_skipped))

        # Adjust the indices so they match the original full_text
        mtc = find_near_matches(linebeg, chunk, max_l_dist=ldist)  # Call fuzzy search to find the match point

        if debugon:
            logging.debug("match: {}".format(mtc))
        if len(mtc) == 0:
            # If there's no match, call the adjust_search function to change the parameters
            linebeg, chunk, ldist = adjust_search(linebeg, chunk, ldist, doc, tries)
        else:
            # If there is a match use the start point of the first match for this
            # TODO: Check that the first match is always the one with the list l_dist or is it the first
            best_match = -1
            for n, m in enumerate(mtc):
                if n == 0:
                    best_match = 0
                elif m.dist < mtc[best_match].dist:
                    best_match = n

            insind = doc.raw_offset(mtc[best_match].start)
            break
    return insind


def adjust_search(srchtxt, chunk, ldist, udoc, tries):
    '''
    Attempt different ways to adjust the search to find the hit for the line break
    Need to achieve 95+% accuracy.
    :param srchtxt: str
        The line beginning fragment from the OCR vol we are looking for
    :param chunk:
        The chunk of the Unicode document we are searching in
    :param ldist: int
        The maximum Levenshtein distance (number of edits required to achieve a match)
    :param udoc:
        The original Unicode document. Needed to get a bigger chunk
    :param tries:
        The number of tries we are currently on
    :return: tuple
        srchtxt - the updated search text, the beginning of the line where the milestone goes from OCR doc
        chunk - the updated chunk to look in from the Unicode document
        ldist - the new maximum Levenshtein distance
    '''

    if tries == 1:
        # First double the chunk
        chunk = udoc.get_search_chunk(2)
        print(" Narrowing search....           ", end='')   # Only print it the first time. Other times, it's already there.

    elif tries == 2:
        # Second try upping ldist from 5 to 8
        ldist = 8

    # elif tries == 3:
    #   chunk = chunk.replace(' ', '')   # remove spaces

    return srchtxt, chunk, ldist


def clean_ocr_line(txt):
    '''
    Clean the line from the OCR volume
    :param txt:
    :return:
    '''

    # Remove leading punctuation and other non-characters
    while txt[0] in ('་', '༅', '༄', '།', ' '):
        txt = txt[1:]
    # Remove double tseks and other ocr anomalies
    txt = txt.replace('།་', '།').replace('།', '། ').replace('  ', ' ').replace('་་', '་')
    # Split on tsek and trim to seven syllables (roughly) if greater than that.
    txt = txt.split('་')
    if len(txt) > 7:
        txt = '་'.join(txt[:7])
    elif len(txt) == 1:
        txt = txt[0]
    else:
        txt = '་'.join(txt)
    return txt


def should_debug(ms):
    global debugon, debugpgst
    if isinstance(debugpgst, int) and debugpgst > 0:
        ms = ms.strip('[]').split('.')[0]
        if ms.isnumeric():
            ms = int(ms)
            if ms < debugpgst:
                debugon = False
            else:
                debugon = True


def do_insertions(inpath, outpath, volflnm, startsat, blankpgs, breaks):
    global avg_ln_len, unidocs, pgs_to_skip, debugon, debugpgst
    msflnm = workspace + '/logs/{}-missed-ms.log'.format(volflnm)
    msout = open(msflnm, 'w')
    # msout.write("Milestones Missed:\n")
    print("Pages to skip: " + ", ".join([str(pg) for pg in pgs_to_skip]))
    print("Ocr volume: " + ocrfolder + '/{}.txt'.format(volflnm))
    vol = OCRVol(ocrfolder + '/{}.txt'.format(volflnm), startat=startsat, skips=pgs_to_skip, badblanks=blankpgs,
                 nospace=nospace)
    avg_ln_len = vol.avg_line_length
    logging.info("Vol has {} lines and is {} characters long".format(vol.line_count, vol.length))
    logging.info("Vol average line length: {}".format(avg_ln_len))

    # Load the Unicode document into which the milestones will be inserted into the custom UniVol class
    set_unidocs(inpath)
    unidoc = get_next_unidoc()
    if unidoc is None:
        msout.close()
        remove(msflnm)  # Don't leave an empty missed-ms log behind for callers to misread
        msg = ("No Unicode .docx or .txt files found in the in directory: {}\n"
               "Put the converted Unicode chunk files for this volume there (not in the "
               "workspace folder itself) and run again.".format(inpath))
        logging.error(msg)
        print("\n" + msg)
        exit(1)
    logging.info("Doing file: {}".format(unidoc.filename))

    # Iterate through the lines in the OCR Volume with the custom iterater that returns just the beginning of the line
    missed_ms = []
    skipped_lines = []
    skipped = 0
    for lnbeg in vol:
        if lnbeg is None or len(lnbeg) == 0:
            continue
        if len(lnbeg) < 10:
            logging.info("Skipping too-short line {}: {}".format(vol.get_page_num(True), lnbeg))
            skipped += 1
            skipped_lines.append(vol.get_page_num(True))
            continue

        ms = vol.get_milestone()  # Get the current milestone string, e.g. [12.4] or [51][51.1]
        currpg = ms.split(']')[0].split('.')[0].replace('[', '')
        # print(currpg)
        should_debug(ms)

        if debugon:
            logging.debug("\n===========================================\n")
            logging.debug("Milestone: {} (Curr pg: {}, Curr Doc: {})".format(ms, vol.get_current_page(), unidoc.filename))

        ind = find_insertion_point(unidoc, lnbeg,
                                   skipped)  # Call function to find the insertion point in the unidoc for ms
        # if '329' in ms:
        #     print("\nunidoc lenght: {}, \ncurr index: {}, \ndiff: {} \navg line length: {}".format(
        #         unidoc.get_length(),
        #         unidoc.index,
        #         unidoc.get_length() - unidoc.index,
        #         vol.avg_line_length));
        #     print (ms)
        #     exit(0)

        if ((ind is False and unidoc.get_length() - unidoc.index < 100)
                or currpg in breaks) and len(unidocs) > 0:
            if currpg in breaks:
                breaks.remove(currpg)
            unidoc.writedoc(outpath)
            unidoc = get_next_unidoc()
            if debugon:
                doclen = unidoc.get_length()
                inddiff = doclen - unidoc.index
                logging.debug("Doc len {}, current ind {}, diff{} ".format(doclen, unidoc.index, inddiff))
            logging.info("\n**********************\nDoing file: {} (Length: {})\n**********************\n".format(
                        unidoc.filename, len(unidoc.text)))
            ind = find_insertion_point(unidoc, lnbeg, skipped)

        if ind is False:
            # If not found, do not insert milestone.
            logging.warning("!!! Milestone {} not found ({}) for: {} !!!!!!!!!!".format(ms, vol.get_page_num(True), lnbeg))
            logging.warning('Doc text area: {}'.format(unidoc.text[unidoc.index:unidoc.index + 30]))
            # logging.warning("Current index: {}, Full Length: {}".format(unidoc.index, len(unidoc.text)))
            # logging.warning('Line beg: {}   Doc text area: {}'.format(lnbeg,
            #                                                           unidoc.text[unidoc.index:unidoc.index + 30]))

            print("\rMilestone {} not found!".format(ms), end='')
            missedstr = ms.replace('][', '/').strip('[]')
            missed_ms.append(missedstr)
            msout.write("{}\n".format(missedstr))
            skipped += 1
            continue

        ind += unidoc.index

        if debugon:
            logging.debug("Line beg: {}".format(lnbeg))
            lbln = len(lnbeg)
            logging.debug("Text chunk: {}#$#$#$#{}".format(unidoc.text[ind - lbln:ind], unidoc.text[ind:ind + lbln]))
        print("\r" + " " * 160, end='')   # Erase previous message
        print("\rInserting: {} ".format(ms), end='')
        unidoc.insert_milestone(ms, ind, vol.get_line_length())
        skipped = 0  # Reset skipped lines

        # Test if end of unidoc. Added "+ 25" for vol. 2 but didn't have it for vol. 1 (adding 25 for vol 99)
        if unidoc.get_length() - unidoc.index + 25 < vol.avg_line_length:
            if debugon:
                logging.debug("Going to next Doc!\nText len: {}, curr index: {}, avg lnlen: {}".format(
                    unidoc.get_length(), unidoc.index, vol.avg_line_length))
            # If we are at the end of a chunk document ...
            unidoc.writedoc(outpath)  # Write it and
            if len(unidocs) > 0:
                # If there are more documents, open the next one (popping it off the top of the list)
                unidoc = get_next_unidoc()
                logging.info(
                    "\n**********************\nDoing file: {} (Length: {})\n**********************\n".format(
                        unidoc.filename, len(unidoc.text)))
            elif vol.get_line_num(True) < vol.line_count:
                # If no more chunk docs left, but still lines in the OCR volume, then notify
                logging.warning("Reached end of unicode Docs but volume at line {} of {}".format(vol.get_line_num(True),
                                                                                                 vol.line_count))
                break

    if isinstance(unidoc, UniVol) and not unidoc.is_written():
        print("\nWriting last file")
        unidoc.writedoc(outpath)

    if len(skipped_lines) > 0:
        msout.write("\n\n****** {} Lines Skipped ******\n".format(len(skipped_lines)))
        for skl in skipped_lines:
            msout.write("{}\n".format(skl))

    msout.close()
    tmpfnm = msflnm.replace('.log', '-tmp.log')
    shutil.copy(msflnm, tmpfnm)
    msmissstr = "****** {} Milestones not inserted for {} ******\n".format(len(missed_ms), volflnm)
    with open(tmpfnm, 'r') as tmpin, open(msflnm, 'w') as newout:
        newout.write(msmissstr)
        newout.writelines(tmpin.readlines())
    remove(tmpfnm)


parser = argparse.ArgumentParser(description='Insert Milestones from OCR in Unicode Docs')
parser.add_argument('-v', '--vol', required=True,
                    help='The Volume Number')
parser.add_argument('-s', '--start', required=True,
                    help='The scan page the volume starts at')
parser.add_argument('-b', '--blank', help="Comma-separated list of numbered pages that are blank in scan "
                                          "but not found in OCR (so MS page numbers fall behind 1)")
parser.add_argument('-br', '--break', help="pages to force new word doc")
parser.add_argument('-i', '--in', default='./tibetan_text_scripts/workspace/in',
                    help='The In Directory with the files')
parser.add_argument('-o', '--out', default='./tibetan_text_scripts/workspace/out',
                    help='The Out Directory with the files')
parser.add_argument('-c', '--clear', action='store_true',
                    help='Reset workspace to rerun: clear out/ and in/temp, clear top-level in/, '
                         'and restore originals from in/bak (to wipe everything, use clear_all.py)'),
parser.add_argument('-ns', '--nospace', action='store_true',
                    help='Match without spaces and map OCR shad variants (༎ ༴ ༑) to the docs\' forms. For OCR that '
                         'leaves out the space after a shad, e.g. BDRC OCR (vol 027)')
parser.add_argument('-d', '--debug', action='store_true',
                    help='Print debugging information')
parser.add_argument('-ds', '--debugstart', default=1,
                    help='Pages to start debuggin on')
args = parser.parse_args()


if __name__ == "__main__":
    kwargs = vars(args)
    for key, value in kwargs.items():
        print(f"{key}: {value}")
    volnum = kwargs['vol']
    if not volnum.isnumeric():
        print("{} is not a number. Bye!".format(volnum))
        exit(0)
    volnum = str(int(volnum)).zfill(3)
    volfile = 'kama-vol-{}'.format(volnum)

    startpg = kwargs['start'] # startsat = 4 This is the ocr page number that should be labeled as milestone 1
    if not startpg.isnumeric():
        print("{} is not a number. Bye!".format(startpg))
        exit(0)
    else:
        startpg = int(startpg)

    indir = kwargs['in']
    print("In directory: {}".format(indir))
    mydir = getcwd()
    print("Current directory: {}".format(mydir))
    if not exists(indir):
        print("The in directory {} does not exist!".format(indir))
        exit(0)

    outdir = kwargs['out']
    if not exists(outdir):
        print("The out directory {} does not exist!".format(outdir))
        exit(0)

    debugon = kwargs['debug']
    nospace = kwargs['nospace']
    debugpgst = kwargs['debugstart']

    # OCR usually seem to start on pg 7, vol 1 starts at 167
    # TODO: Make this a script parameter
    pgs_to_skip = [item.strip() for item in kwargs['blank'].split(",")] \
        if kwargs['blank'] is not None else list()  # pgs_to_skip are pages in the OCR vol to be skipped without incrementing the milestone number
    # if int(volnum) == 1:
    #    pgs_to_skip = list(range(171, 177))  # for Kama vol 1 use list(range(171, 177)) vols 2 & 3 skip nothing

    # Set up the logging
    currdt = datetime.datetime.now()
    currdt = currdt.strftime("%Y-%m-%d_%H-%M")
    logging.basicConfig(filename='{}/logs/{}-{}.log'.format(workspace, volfile, currdt), filemode='w',
                        format='(%(levelname)s) %(message)s', level=logging.DEBUG)

    if kwargs['clear']:
        clear_files()
    blanks = [] if not kwargs['blank'] else kwargs['blank'].split(',')
    breaks = [] if not kwargs['break'] else kwargs['break'].split(',')
    do_insertions(indir, outdir, volfile, startpg, blanks, breaks)
    txtfiles = glob(join(indir, '*.txt'))
    for txt in txtfiles:
        shutil.move(txt, join(indir, 'temp', basename(txt)))
    origfiles = glob(join(indir, 'temp', '*.docx'))
    for fl in origfiles:
        dest = join(indir, basename(fl))
        shutil.move(fl, dest)

    print("Done!")

