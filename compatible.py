"""Alternative startup for the Windows x64 Python 3.12 installation."""
import os, sys, subprocess, runpy
from pathlib import Path
root = Path(__file__).resolve().parent
engine = root / '.compat032'
wheel = ('https://github.com/abetlen/llama-cpp-python/releases/download/'
         'v0.3.2/llama_cpp_python-0.3.2-cp312-cp312-win_amd64.whl')

def launch(mode):
    if mode == 'model':
        sys.path.insert(0,str(engine))
        import llama_cpp
        assert llama_cpp.__version__ == '0.3.2'
        runpy.run_path(str(root/'app.py'),run_name='__main__')

if __name__=='__main__':
    os.chdir(root)
    os.environ.pop('HF_HUB_OFFLINE',None)
    os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING']='1'
    if not (engine/'llama_cpp/__init__.py').exists():
        print('Installing the Windows compatibility build...')
        subprocess.check_call([sys.executable,'-m','pip','install','--no-deps','--target',str(engine),wheel])
    launch('model')
