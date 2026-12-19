"""Read the March 2025 IEG snapshot distributed by the World Bank (CC BY 4.0)."""
from pathlib import Path
import collections
import csv
import hashlib
import io
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile
import json
from datetime import datetime

ARCHIVE = 'https://reproducibility.worldbank.org/catalog/546/download/1602/RR_WLD_2026_639.zip'
DIGEST = 'dde93db91ff29c28332849ce91d56821c7ea63f1563a9a7b816efea0ba749f6e'

def download(url):
    return subprocess.check_output(['curl','--fail','--silent','--show-error','--location',
                                    '--retry','2','--max-time','60',url])

def evaluation_rows():
    raw = Path('wb.zip').read_bytes() if Path('wb.zip').exists() else download(ARCHIVE)
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('World Bank archive changed. Check the new schema before comparing results.')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        def member(suffix):
            return archive.read(next(x for x in archive.namelist() if x.endswith(suffix)))
        repairs = csv.DictReader(io.StringIO(member('_patches.csv').decode('utf8')))
        patches = {r['project_id']: r['patched_value'] for r in repairs if r['field']=='lessons'}
        source = member('Lessons_2025-03-12.xlsx')
    with zipfile.ZipFile(io.BytesIO(source)) as book:
        strings = [''.join(e.itertext()) for e in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        sheet = ET.fromstring(book.read('xl/worksheets/sheet1.xml')).find('{*}sheetData')
        for row in sheet[1:]:
            record = {}
            for cell in row:
                v = cell.findtext('{*}v')
                if v is not None:
                    record[cell.get('r')[0]] = strings[int(v)] if cell.get('t')=='s' else v
            record['W'] = ' '.join(patches.get(record['A'], record['W']).split())
            yield record

