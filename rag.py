"""Shared retrieval and generation for the app and the experiment."""
from pathlib import Path
import os, time
import faiss
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
CACHE = Path(os.getenv('UNH_CACHE', ROOT / 'weights'))
MODELS = {
    'TinyLlama': ('TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF','tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf'),
    'Qwen2.5': ('bartowski/Qwen2.5-1.5B-Instruct-GGUF','Qwen2.5-1.5B-Instruct-Q4_K_M.gguf'),
    'SmolLM2': ('bartowski/SmolLM2-1.7B-Instruct-GGUF','SmolLM2-1.7B-Instruct-Q4_K_M.gguf')
}
PROMPTS = {
    'Basic': 'Answer briefly using the passages.',
    'Strict': 'Use only the passages. If any requested detail is missing, reply exactly "Insufficient information." Otherwise answer briefly and cite the supporting ID in brackets, like [D03].'
}

def download(repo, filename):
    from huggingface_hub import hf_hub_download, try_to_load_from_cache
    path = CACHE / Path(filename).name
    if path.exists():
        return str(path)
    cached = try_to_load_from_cache(repo, filename)
    if isinstance(cached, str):
        return cached
    return hf_hub_download(repo, filename)

class Search:
    def __init__(self):
        repo = 'sentence-transformers/all-MiniLM-L6-v2'
        self.tokenizer = Tokenizer.from_file(download(repo,'tokenizer.json'))
        self.tokenizer.no_padding()
        self.tokenizer.enable_truncation(max_length=256)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        self.encoder = ort.InferenceSession(download(repo,'onnx/model.onnx'), options, providers=['CPUExecutionProvider'])
        self.docs = {}
        for path in sorted(DATA.glob('D??.txt')):
            body,url = path.read_text(encoding="utf-8-sig").strip().split('\n\nSource: ')
            self.docs[path.stem] = (body,url)
        self.index = faiss.IndexFlatIP(384)
        for body,url in self.docs.values():
            self.index.add(self.embed(body))

    def embed(self,text):
        ids = np.array([self.tokenizer.encode(text).ids[:256]],dtype=np.int64)
        inputs = dict(input_ids=ids,attention_mask=np.ones_like(ids),token_type_ids=np.zeros_like(ids))
        # Each input is encoded alone, so no padding needs to be removed.
        vector = self.encoder.run(None,inputs)[0].mean(axis=1)
        faiss.normalize_L2(vector)
        return vector

    def retrieve(self,question):
        _, positions = self.index.search(self.embed(question),2)
        return [list(self.docs)[i] for i in positions[0]]

def load_model(name,threads=6):
    from llama_cpp import Llama
    chat_format = 'zephyr' if name=='TinyLlama' else "chatml"
    return Llama(model_path=download(*MODELS[name]), chat_format=chat_format,
                 n_ctx=1536,n_threads=threads,
                 n_threads_batch=threads,verbose=False,seed=42)

def answer(model,search,question,ids,mode):
    context = '\n\n'.join(search.docs[i][0] for i in ids)
    message = f'{question}\n{PROMPTS[mode]}'
    started = time.perf_counter()
    response = model.create_chat_completion(messages=[dict(role='system',content='You answer student questions using these UNH passages.\n'+context),dict(role='user',content=message)],
                                            temperature=0,max_tokens=72)
    choice = response['choices'][0]
    return choice['message']['content'].strip(),round(time.perf_counter()-started,3),choice['finish_reason']
