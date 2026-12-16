"""Exercise the same local HTTP endpoint as the presentation. Uses model weights."""
import json
from urllib.request import Request,urlopen
from app import start
from score import read

def test():
    server=start(0)
    url='http://127.0.0.1:%d'%server.server_port
    try:
        assert b'Compare all three' in urlopen(url).read()
        assert b'Q26' in urlopen(url+'/results').read()
        pairs={r['ID']:r['Sources'] for r in read('outputs.csv')}
        for q in read('data/Questions.csv'):
            assert ' '.join(server.assistant.search.retrieve(q['Question']))==pairs[q['ID']]
        for name in ['Qwen2.5','SmolLM2','TinyLlama']:
            body=dict(question=read('data/Questions.csv')[1]['Question'],mode='Basic',model=name)
            data=json.load(urlopen(Request(url+'/ask',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})))
            assert data.get('model')==name and data['reply'] and len(data['sources'])==2,data
            print(name,data['reply'],flush=True)
    finally:
        server.shutdown()
        server.server_close()

if __name__=='__main__':
    test()
