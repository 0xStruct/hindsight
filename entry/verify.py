"""Usage: python3 verify.py evidence.txt answer.json. This checks grounding strings only."""
import json,re,sys
from pathlib import Path

def check(text,answer):
    records={}
    for block in text.strip().split('\n\n'):
        title,_,body=block.partition('\n')
        for ref in re.findall(r'\bP\d{6}-(?:ICRR|PPAR)\b',title):
            records.setdefault(ref,[]).append(' '.join(body.split()))
    evidence=answer.get('evidence',[])
    if not evidence:
        return ['No references supplied']
    results=[]
    for item in evidence:
        ref=item.get('review_id','')
        quote=' '.join(item.get('fragment','').split())
        if ref not in records: status='ID absent'
        elif not quote or len(quote.split())>18: status='Check fragment length'
        elif any(quote in body for body in records[ref]): status='Text match'
        else: status='Fragment absent'
        results.append(f'{ref}  {status}')
    return results

if __name__=='__main__':
    source,answer=map(Path,sys.argv[1:])
    for result in check(source.read_text(),json.loads(answer.read_text())):print(result)
    print('Read the evidence to verify meaning, country attribution and independence.')
