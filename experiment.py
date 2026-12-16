import csv
from rag import DATA, ROOT, MODELS, Search, load_model, answer

def run():
    search = Search()
    with open(DATA/'Questions.csv',encoding='utf-8-sig') as f:
        questions = list(csv.DictReader(f))
    pairs = [(q['ID'],q['Question'],search.retrieve(q['Question'])) for q in questions]
    path = ROOT/'outputs.csv'
    done = set()
    if path.exists():
        with open(path,encoding='utf8') as f:
            done = {(r['Model'],r['ID'],r['Prompt']) for r in csv.DictReader(f)}
    with open(path,'a',newline='',encoding='utf8') as f:
        writer = csv.writer(f)
        if not f.tell():
            writer.writerow(['Model','ID','Prompt','Sources','Answer','Seconds','Finish'])
        for name in MODELS:
            model = load_model(name)
            for i,(qid,question,ids) in enumerate(pairs):
                # Alternate which prompt benefits from a cached prefix.
                modes = ['Basic','Strict'] if i%2==0 else ['Strict','Basic']
                for mode in modes:
                    if (name,qid,mode) in done:
                        continue
                    result = answer(model,search,question,ids,mode)
                    writer.writerow([name,qid,mode,' '.join(ids),*result])
                    f.flush()
                    print(name,qid,mode,result[1],flush=True)
            model.close()

if __name__ == '__main__':
    run()
