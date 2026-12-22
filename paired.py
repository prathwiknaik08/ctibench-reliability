"""Exploratory exact two-sided McNemar tests on paired predictions. Python 3.9+."""
import csv, io, math, sys, zipfile
from collections import Counter

def compare(split,policy,pairs):
    pairs=list(pairs)
    wins=sum(a and not b for a,b in pairs)
    losses=sum(b and not a for a,b in pairs)
    n=wins+losses
    p=min(1,2*sum(math.comb(n,j) for j in range(min(wins,losses)+1))/2**n)
    out.writerow([split,policy,len(pairs),wins,losses,round(100*(wins-losses)/len(pairs),4),round(p,6)])

with zipfile.ZipFile(sys.argv[1]) as z,open('paired.csv','w',newline='') as fh:
    out=csv.writer(fh)
    out.writerow('task comparison n first_only_correct second_only_correct first_minus_second_pp p_unadjusted'.split())
    for task in ['mcq','rcm','rcm-2021']:
        path,=[x for x in z.namelist() if x.endswith('/evaluation/responses/cti-'+task+'-responses.tsv')]
        data=csv.DictReader(io.StringIO(z.read(path).decode()),delimiter='\t')
        pairs={3:[],4:[],5:[]}
        all_rows=[];shared=[]
        for row in data:
            y=row.pop('GT').upper()
            r={k:v.upper() for k,v in row.items()}
            def valid(v):
                return v in ('A','B','C','D') if task=='mcq' else v.startswith('CWE-')
            if task=='rcm':
                a,b=r['Gemini-1.5'],r['LLAMA3-70B']
                all_rows.append((a==y,b==y))
                if valid(a) and valid(b): shared.append(all_rows[-1])
            votes=Counter(v for v in r.values() if valid(v))
            if not votes: continue
            pred,num=votes.most_common(1)[0]
            for k in pairs:
                if num>=k: pairs[k].append((pred==y,r['ChatGPT-4']==y))
        for k in pairs: compare(task,str(k)+' votes vs GPT4',pairs[k])
        if all_rows:
            compare(task,'Gemini vs Llama70B all',all_rows)
            compare(task,'Gemini vs Llama70B shared valid',shared)
