"""From a built Hindsight index, run python entry/prepare.py inside hindsight/.
The retrieval module reads its inputs from the working directory.
"""
from pathlib import Path
import sys, json, hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from retrieval import tests, order, mix, rows, enc
manifest={}
for case in ['parks','connections']:
    test=tests[case]
    (ROOT/f'{case}.txt').write_text(test['proposal']+'\n')
    ranks=[order(q)[2] for q in [test['proposal']]+test['expand']]
    for label,ix in [('hybrid',ranks[0]),('expanded',mix(ranks))]:
        selected=[]
        tokens=0
        for i in ix:
            ids,txt=rows[i]
            block=','.join(ids)+'\n'+txt+'\n\n'
            n=len(enc.encode_ordinary(block))
            if tokens+n>32000: break
            tokens+=n
            selected.append(block)
        data=''.join(selected)
        file=f'{case}-{label}.txt'
        (ROOT/file).write_text(data)
        manifest[file]={'chunks':len(selected),'cl100k_base':len(enc.encode_ordinary(data)),
                        'sha256':hashlib.sha256(data.encode()).hexdigest()}
        assert manifest[file]['cl100k_base']<=32000
archive=(ROOT.parent/'lessons.txt').read_bytes()
manifest['../lessons.txt']={'cl100k_base':len(enc.encode_ordinary(archive.decode())),
                          'sha256':hashlib.sha256(archive).hexdigest()}
(ROOT/'inputs.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(manifest)
