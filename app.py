"""Run python app.py to open the student interface on this computer."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import webbrowser
from rag import ROOT, MODELS, PROMPTS, Search, load_model, answer

class Assistant:
    def __init__(self):
        self.search = Search()
        self.lock = threading.Lock()
        self.model = None
        self.active = None
        self.last_question = None

    def ask(self, question, name='Qwen2.5', mode='Strict'):
        if name not in MODELS or mode not in PROMPTS:
            raise ValueError('Unknown selection')
        if question != self.last_question:
            self.ids = self.search.retrieve(question)
            self.last_question = question
        # Keep only one generator in memory on student laptops.
        if name != self.active:
            if self.model is not None:
                self.model.close()
                self.model = None
                self.active = None
            print('Loading',name,flush=True)
            self.model = load_model(name,threads=2)
            self.active = name
        reply, seconds, finish = answer(self.model,self.search,question,self.ids,mode)
        return dict(model=name,mode=mode,reply=reply,seconds=seconds,short=finish=='length',
                    sources=[self.search.docs[i] for i in self.ids])

class Handler(BaseHTTPRequestHandler):
    def send(self,content,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path == '/results':
            return self.send((ROOT/'Compare.html').read_bytes(),'text/html')
        if self.path.split('?')[0] != '/':
            return self.send_error(404)
        self.send((ROOT/'index.html').read_bytes(),'text/html')

    def do_POST(self):
        try:
            size = int(self.headers.get('Content-Length','0'))
            if self.path != '/ask' or not 0 < size <= 4096:
                return self.send_error(400)
            data = json.loads(self.rfile.read(size))
            question = data['question'].strip()
            if not 1 <= len(question) <= 300:
                return self.send_error(400)
            with self.server.assistant.lock:
                try:
                    result = self.server.assistant.ask(question,data['model'],data['mode'])
                except Exception as exc:
                    import traceback
                    traceback.print_exc()
                    result = dict(error=type(exc).__name__ + ' — Check your connection and disk space, then retry. See the command window for details.')
            self.send(json.dumps(result).encode(),'application/json')
        except (ValueError,KeyError,TypeError,AttributeError):
            self.send_error(400)

def start(port=8765):
    server = ThreadingHTTPServer(('127.0.0.1',port),Handler)
    print('Loading MiniLM. New models download when selected.')
    server.assistant = Assistant()
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server

if __name__=='__main__':
    server = start()
    url = 'http://127.0.0.1:8765/'
    print('Open',url,' | Press Ctrl+C to quit.')
    webbrowser.open(url)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.shutdown()
