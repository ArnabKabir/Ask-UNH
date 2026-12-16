"""Paired analysis of a finished review. Run with Python 3, no extra packages."""
from score import read,save
import re

def analyze():
    rows=read('review.csv')
    assert len(rows)==180 and all(r['Grade'] for r in rows)
    summary=[]
    for model in ['Qwen2.5','SmolLM2','TinyLlama']:
        pairs={p:{r['ID']:r for r in rows if r['Model']==model and r['Prompt']==p} for p in ('Basic','Strict')}
        basic,strict=pairs.values()
        assert set(basic)==set(strict) and len(basic)==30
        changes=[(basic[k]['Grade'],strict[k]['Grade']) for k in basic]
        supported=[r for r in strict.values() if r['Source ID']]
        citations=[set(re.findall(r'\bD0[1-6]\b',r['Answer'])) for r in supported]
        summary.append(dict(Model=model,
          Retained=sum(a==b=='c' for a,b in changes),
          Lost=sum(a=='c' and b!='c' for a,b in changes),
          Gained=sum(a!='c' and b=='c' for a,b in changes),
          CorrectToRefusal=changes.count(('c','x')),
          UnsupportedToRefusal=changes.count(('u','x'))+changes.count(('u','r')),
          StrictExpectedID=sum(r['Source ID'] in ids for ids,r in zip(citations,supported)),
          StrictOutsidePair=sum(bool(ids-set(r['Sources'].split())) for ids,r in zip(citations,supported))))
    save('paired.csv',summary)
    print(*summary,sep='\n')

if __name__=='__main__':
    analyze()
