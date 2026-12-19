import json,itertools,csv
from pathlib import Path
import bm25s
from embed import np,model,tiktoken
tests=json.loads(Path('tests.json').read_text())
sources=json.loads(Path('sources.json').read_text())
rows=json.loads(Path('chunks.json').read_text())
texts=[s for ids,s in rows]
enc=tiktoken.get_encoding('cl100k_base')
lengths=np.array([len(enc.encode_ordinary(','.join(ids)+'\n'+s+'\n\n')) for ids,s in rows])
index=bm25s.BM25()
index.index(bm25s.tokenize(texts,show_progress=False),show_progress=False)
encode=model()
vec=np.load('vectors.npy')
def order(q):
    tokens=bm25s.tokenize(q,return_ids=False,show_progress=False)[0]
    b=index.get_scores(tokens)
    v=vec@encode(['Represent this sentence for searching relevant passages: '+q])[0]
    bo=np.argsort(-b,kind='stable')
    vo=np.argsort(-v,kind='stable')
    fusion=1/(61+vo.argsort())+(b>0)/(61+bo.argsort())
    return bo,vo,np.argsort(-fusion,kind='stable')
def mix(orders):
    return list(dict.fromkeys(itertools.chain.from_iterable(zip(*orders))))
def norm(s):return ''.join(s.lower().split())
