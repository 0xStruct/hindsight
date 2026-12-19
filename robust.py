from retrieval import Path, csv, json, mix, norm, np, order, rows, lengths, sources, tests
variants=json.loads(Path('variants.json').read_text())
log=[]
for key,test in tests.items():
    experts=[order(q)[2] for q in test['expand']]
    for version,q in enumerate([test['proposal']]+variants[key]):
        base=order(q)[2]
        for name,idx in [('hybrid',base),('expanded',mix([base]+experts))]:
            cost=np.cumsum(lengths[idx])
            at=np.argsort(idx)
            for target in test['targets']:
                aim=target if '-' in target else target+'-ICRR'
                needle=norm(sources[target][1])
                best=min(at[i] for i,(ids,s) in enumerate(rows) if aim in ids and needle in norm(s))
                log.append([key,name,version,target,int(cost[best])])
    for m in ['hybrid','expanded']:
        print(key,m,[[sum(k==key and method==m and v==i and cost<=budget for k,method,v,p,cost in log) for i in range(5)] for budget in (32000,128000)])
with open('robustness.csv','w') as f:
    writer=csv.writer(f)
    writer.writerow(['case','method','version','source','passage_tokens'])
    writer.writerows(log)
