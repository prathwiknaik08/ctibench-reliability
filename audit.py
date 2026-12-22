"""Python 3.9+ | python3 audit.py /path/to/cti-bench-main.zip
Uses published labels only. No inference, networking or unpickling.
"""
import csv, io, sys, zipfile, math, hashlib
from collections import Counter
from pathlib import Path

def wilson(c,n):
    z=1.96
    mid=(c+z*z/2)/(n+z*z)
    half=z*math.sqrt(c*(n-c)/n+z*z/4)/(n+z*z)
    return [round(100*v,3) for v in (mid-half,mid+half)]

def pct(x,n):
    return round(100*x/n,3)

with zipfile.ZipFile(sys.argv[1]) as z, open('scores.csv','w',newline='') as sf, open('agreement.csv','w',newline='') as af:
    scores, agreement=csv.writer(sf),csv.writer(af)
    scores.writerow('split model n correct invalid valid_only_pct all_rows_pct all_lo95 all_hi95'.split())
    agreement.writerow('split min_votes n accepted correct wrong coverage_pct accuracy_pct lo95 hi95 gpt4_same_subset_pct'.split())
    for task,size in [('mcq',2500),('rcm',1000),('rcm-2021',1000)]:
        suffix='evaluation/responses/cti-'+task+'-responses.tsv'
        filename,=[p for p in z.namelist() if p.endswith(suffix)]
        raw=z.read(filename)
        print(task,hashlib.sha256(raw).hexdigest())
        header,*rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
        assert len(rows)==size and len(header)==6 and all(len(r)==6 for r in rows)
        rows=[[x.upper() for x in r] for r in rows]
        def valid(x):
            return x in ('A','B','C','D','X') if task=='mcq' else x.startswith('CWE-')
        assert all(valid(r[0]) and r[0]!='X' for r in rows)
        for i,model in enumerate(header[1:],1):
            good=sum(r[i]==r[0] for r in rows)
            n=sum(valid(r[i]) for r in rows)
            scores.writerow([task,model,size,good,size-n,pct(good,n),pct(good,size),*wilson(good,size)])
        for k in (3,4,5):
            accepted=correct=ref=0
            for r in rows:
                votes=Counter(x for x in r[1:] if valid(x) and x!='X')
                if not votes: continue
                winner,count=votes.most_common(1)[0]
                if count<k: continue
                accepted+=1
                correct+=int(winner==r[0])
                ref+=int(r[header.index('ChatGPT-4')]==r[0])
            agreement.writerow([task,k,size,accepted,correct,accepted-correct,pct(accepted,size),pct(correct,accepted),*wilson(correct,accepted),pct(ref,accepted)])

# Exact expectation under independent label permutations within each gold letter.
# Preserves each model's confusion matrix, including its X responses.
from collections import defaultdict
from random import Random
with zipfile.ZipFile(sys.argv[1]) as z:
    f,=[p for p in z.namelist() if p.endswith('evaluation/responses/cti-mcq-responses.tsv')]
    _,*mcq=csv.reader(io.StringIO(z.read(f).decode('utf-8-sig')),delimiter='\t')
groups=defaultdict(list)
for gold,*answers in mcq:
    groups[gold.upper()].append([a.upper() for a in answers])
obs=sum(len(set(a))==1 and a[0] in 'ABCD' and a[0]!=g for g,rs in groups.items() for a in rs)
expect=0
for gold,rs in groups.items():
    for label in 'ABCD':
        if label!=gold:
            expect+=len(rs)*math.prod(col.count(label)/len(rs) for col in zip(*rs))
rng=Random(42)
b=1000
null=[]
for _ in range(b):
    count=0
    for gold,rs in groups.items():
        cols=[list(col) for col in zip(*rs)]
        for col in cols[1:]: rng.shuffle(col)
        count+=sum(a==c==d==e==f and a!=gold and a in 'ABCD' for a,c,d,e,f in zip(*cols))
    null.append(count)
assert obs==108
print('MCQ unanimous errors: observed, null expectation, ratio, max shuffled, exceedances, trials')
print(obs,expect,obs/expect,max(null),sum(v>=obs for v in null),b)
