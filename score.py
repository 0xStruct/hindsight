from retrieval import Path, csv, json, mix, norm, np, order, rows, lengths, sources, tests
result=[]
for key,test in tests.items():
    orders=[order(q) for q in [test['proposal']]+test['expand']]
    for name,idx in [('BM25',orders[0][0]),('BGE',orders[0][1]),('hybrid',orders[0][2]),('expanded',mix([o[2] for o in orders]))]:
        cost=np.cumsum(lengths[idx])
        at=np.argsort(idx)
        out=[]
        for target in test['targets']:
            aim=target if '-' in target else target+'-ICRR'
            needle=norm(sources[target][1])
            anyhit=[i for i,(ids,s) in enumerate(rows) if aim in ids]
            hits=[i for i in anyhit if needle in norm(rows[i][1])]
            best=min(at[i] for i in hits)
            r=dict(case=key,method=name,source=target,phrase=sources[target][1],passage_rank=int(best+1),passage_tokens=int(cost[best]),source_tokens=int(cost[min(at[i] for i in anyhit)]))
            result.append(r)
            out.append(r)
        print(key,name,[(k,sum(r['passage_tokens']<=k for r in out),sum(r['source_tokens']<=k for r in out)) for k in [8000,32000,128000]])
        if name=='expanded':print([(r['source'],r['passage_tokens']) for r in out])
with open('results.csv','w') as f:
    log=csv.DictWriter(f,fieldnames=list(result[0]))
    log.writeheader()
    log.writerows(result)
