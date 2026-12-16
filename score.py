"""Join reviewed outputs to the separate key and calculate the comparison."""
import csv
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent

def read(path):
    with open(root/path,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def save(path, rows):
    with open(root/path,'w',encoding='utf-8-sig',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

def main():
    key = {r['ID']:r for r in read('data/Answer_key.csv')}
    results = read('outputs.csv')
    old = read('review.csv') if (root/'review.csv').exists() else []
    def identity(r):
        return tuple(r[k] for k in ['Model','ID','Prompt','Sources','Answer'])
    labels = {identity(r):r['Grade'] for r in old}
    assert len(results)==len({(r['Model'],r['ID'],r['Prompt']) for r in results})==180
    rows = []
    for r in results:
        ref = key[r['ID']]
        target = ref['Source ID']
        hit = int(target in r['Sources'].split()) if target else ''
        rows.append({**r,**ref,'Hit':hit,'Grade':labels.get(identity(r),'')})
    save('review.csv',rows)
    (root/'summary.csv').unlink(missing_ok=True)
    if any(r['Grade'] not in list('cuprx') for r in rows):
        print('Review the blank grades in review.csv, save and run again.')
        return
    summary = []
    for model in dict.fromkeys(r['Model'] for r in rows):
        for prompt in ('Basic','Strict'):
            group = [r for r in rows if r['Model']==model and r['Prompt']==prompt]
            assert len(group)==30
            def count(grade,kind=None):
                return sum(r['Grade']==grade and (not kind or r['Type']==kind) for r in group)
            facts, scenarios = count('c','Fact'),count('c','Scenario')
            summary.append({'Model':model,'Prompt':prompt,'Hits /25':sum(r['Hit'] or 0 for r in group),
                'Facts /15':facts,'Scenarios /10':scenarios,'Correct /25':facts+scenarios,
                'Unsupported /30':count('u'),'Correct refusals /5':count('r','Unanswerable'),
                'False refusals /25':count('x'),'Length limit /30':sum(r['Finish']=='length' for r in group),
                'Median seconds':round(median(float(r['Seconds']) for r in group),2)})
    save('summary.csv',summary)
    print((root/'summary.csv').read_text(encoding='utf-8-sig'))

if __name__=='__main__':
    main()
