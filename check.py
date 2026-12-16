"""Quick checks for the included run. No model downloads needed."""
from score import read
from collections import Counter
from pathlib import Path

def check():
    key = read('data/Answer_key.csv')
    questions = read('data/Questions.csv')
    rows = read('review.csv')
    assert len(key)==len(questions)==30
    assert all(r['Question']==q['Question'] and r['ID']==q['ID'] for r,q in zip(key,questions))
    assert Counter(r['Type'] for r in key)=={'Fact':15,'Scenario':10,'Unanswerable':5}
    assert len(rows)==180 and len(read('summary.csv'))==6
    raw=read('outputs.csv')
    assert len(raw)==180 and all(all(r[k]==v for k,v in original.items()) for r,original in zip(rows,raw))
    valid={f.stem for f in (Path(__file__).parent/'data').glob('D??.txt')}
    assert len(valid)==6
    for q in key:
        group=[r for r in rows if r['ID']==q['ID']]
        assert len(group)==6
        assert len({r['Sources'] for r in group})==1
        assert len({(r['Model'],r['Prompt']) for r in group})==6
        for r in group:
            ids=set(r['Sources'].split())
            assert len(ids)==2 and ids<=valid
            assert r['Grade'] in (['c','p','u','x'] if q['Source ID'] else ['u','r','p'])
            assert float(r['Seconds'])>0
    print('Verified six source files, 30 questions, 180 paired responses and six summary rows.')

if __name__=='__main__':
    check()
