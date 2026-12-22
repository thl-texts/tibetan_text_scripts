"""Make THL bibl records (tibbibl XML) for one volume of the Kama catalog spreadsheet.

Usage: python make_kama_bibls.py VOL [OUTDIR]     (default OUTDIR: ../Kama/bibls)

Follows the km-tg format in ../thlib-texts-xml, plus notes and title comments. Rows without a
text number are skipped, blank pages are not recorded, and rows with no author get no
<origination>. Validates against xtibbibl3.dtd and never overwrites an existing record.
Written for vol 1. The Annotations Author, OUT, Vol. 2nd Let, BlankPagesNoNumber and NGB columns
are NOT handled: decide on markup before running later volumes. Cell comments are only used on
the title column.
"""
import os
import re
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as E
from datetime import date
from xml.sax.saxutils import escape

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')
ODS = B + 'Kama/Catalog/Nyingma Kama Catalog Current from 1_18_23.ods'
DTD = B + 'thlib-texts-xml/xml/dtds/xtibbibl3.dtd'
T='{urn:oasis:names:tc:opendocument:xmlns:table:1.0}';X='{urn:oasis:names:tc:opendocument:xmlns:text:1.0}';O='{urn:oasis:names:tc:opendocument:xmlns:office:1.0}'


def rows():
    r=E.fromstring(zipfile.ZipFile(ODS).read('content.xml'))
    t=next(r.iter(T+'table'));n=0;out=[]
    for row in t.iter(T+'table-row'):
        rep=int(row.get(T+'number-rows-repeated','1'));c=[];cm={}
        for cell in row:
            if cell.tag not in(T+'table-cell',T+'covered-table-cell'):continue
            v='\n'.join(''.join(p.itertext()) for p in cell.findall(X+'p'))
            a=cell.find(O+'annotation')
            if a is not None: cm[len(c)]=''.join(a.itertext())
            k=int(cell.get(T+'number-columns-repeated','1'))
            c+=[v]*(k if v or k<200 else 0)
        c+=['']*(39-len(c)); out.append((n+1,c,cm)); n+=rep
    return out


e=lambda s:escape(' '.join(s.split()))
def rec(c,cm):
    n=int(c[0]); i='km-tg-%04d-bib'%n
    (sp,sl),(ep,el)=c[12].split('.'),c[13].split('.')
    marg=''.join(f'\n        <physfacet type="margin" n="{H[j]}" lang="tib" rend="tib">{e(c[j])}</physfacet>' for j in range(30,34) if c[j])
    note=f'\n        <note lang="eng">{e(c[5])}</note>' if c[5] else ''
    dox=''.join(f'\n            <term type="doxcat" n="{k+1}">{e(x)}</term>' for k,x in enumerate(c[21:30]) if x)
    au=f'''
    <origination>
        <respdecl type="author">
            <persName type="author" lang="tib" rend="tib">{e(c[3])}</persName>
        </respdecl>
    </origination>''' if c[3].strip() else ''
    disc=''
    if 2 in cm: disc='\n            <discussion type="normalized-title" lang="eng" rend="info">'+e(re.sub(r'^\d{4}-\d\d-\d\dT[\d:]{8}','',cm[2]))+'</discussion>'
    t=e(c[2])
    return i,f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- For stand-alone validation: <!DOCTYPE tibbibl SYSTEM "http://www.thlib.org/global/xml/dtds/xtibbibl3.dtd"> -->
<tibbibl id="{i}" level="text">
    <controlinfo>
        <sysid>{i}.xml</sysid>
        <date>{date.today().isoformat()}</date>
        <respStmt n="creator">
            <resp>XML Creator</resp>
            <name n="ndg">Than Grove</name>
        </respStmt>
        <respStmt n="cataloger">
            <resp>Catalogers</resp>
            <name n="jm">Jimmy MacNee</name>
            <name n="snw">Steven Weinberger</name>
        </respStmt>
        <resources>
            <xref n="parent-cat">km/tg/km-tg-cat.xml</xref>
        </resources>
    </controlinfo>
    <tibiddecl scheme="thl">
        <tibid type="collection" system="sigla">Km<tibid type="edition" system="letter">Tsering Gyatso<altid lang="tib">ཚེ་རིང་རྒྱ་མཚོ།</altid>
                <tibid type="edition" system="sigla">Tg<tibid type="text" system="number">{n}</tibid>
                    <tibid type="volume" system="number">{c[6]}<altid system="letter" lang="tib">{e(c[7])}</altid>
                        <tibid type="text" system="number">{c[9]}</tibid>
                    </tibid>
                </tibid>
            </tibid>
        </tibid>
        <idno type="thl" n="old">{n}</idno>
    </tibiddecl>
    <pubdecl>
        <publicationStmt>
            <publisher n="digital">Tibetan and Himalayan Library</publisher>
        </publicationStmt>
    </pubdecl>
    <physdecl>
        <pagination>
            <rs type="vol" n="{c[6]}">
                <rs type="pagination" n="start">
                    <num type="page">{sp}</num>
                    <num type="line">{sl}</num>
                </rs>
                <rs type="pagination" n="end">
                    <num type="page">{ep}</num>
                    <num type="line">{el}</num>
                </rs>
            </rs>
        </pagination>
        <extentdecl type="sides">
            <extent class="total">{int(ep)-int(sp)+1}</extent>
        </extentdecl>{marg}{note}
    </physdecl>
    <intelldecl>
        <doxography type="category" n="assigned">{dox}
        </doxography>
    </intelldecl>{au}
    <titlegrp>
        <titledecl n="normalized-title">
            <title type="normalized-title" lang="tib" rend="tib">{t}</title>{disc}
        </titledecl>
        <titleinfo>
            <titlediv subtype="title-line" type="front">
                <titledecl>
                    <title lang="tib" type="title-line" rend="tib">{t}</title>
                </titledecl>
                <pagination/>
            </titlediv>
        </titleinfo>
    </titlegrp>
</tibbibl>
'''


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    vol = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else B + 'Kama/bibls'
    os.makedirs(out, exist_ok=True)
    R = rows()
    H = R[0][1]
    done = bad = 0
    for _, c, cm in R[1:]:
        if c[6] != vol or not c[0]:
            continue
        i, x = rec(c, cm)
        p = os.path.join(out, i + '.xml')
        if os.path.exists(p):
            sys.exit(p + ' already exists; not overwriting')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(x)
        done += 1
        v = subprocess.run(['xmllint', '--noout', '--dtdvalid', DTD, p], capture_output=True, text=True)
        if v.returncode:
            bad += 1
            print(i, v.stderr[:600])
    print(done, 'written; invalid:', bad)
