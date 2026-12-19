from replay import evaluation_rows
from pathlib import Path
import tiktoken, json
rows=list(evaluation_rows())
enc=tiktoken.get_encoding('cl100k_base')
groups={}
for r in rows:groups.setdefault(r['W'],[]).append(r)
def make(s,rs):
    return ' | '.join(r['A']+'-'+r['N']+' '+r['M']+' '+r.get('D','')+' '+r.get('B','') for r in rs)+'\n'+s+'\n\n'
full=''.join(make(s,rs) for s,rs in groups.items())
Path('lessons.txt').write_text(full)
print(len(groups),len(enc.encode_ordinary(full)),len(full))
