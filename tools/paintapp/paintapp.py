"""A page on this computer: upload a picture, write a prompt, run it on the local Stable Diffusion model (the one the sprites are painted with).
  python tools/paintapp/paintapp.py [port]      or double-click "Paint app.bat"
Only this computer can reach it. Results are in build/paintapp. The model loads with the first picture and is let go after 4 idle minutes, so that other paint jobs can have the graphics card."""
import base64, io, json, os, queue, subprocess, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image
import models
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'build', 'paintapp'); os.makedirs(OUT, exist_ok=True)
ROOT = os.environ.get('FOOOCUS_ROOT', 'C:/development/fooocus/Fooocus_win64_2-5-0'); PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 7870; IDLE = 240; models.setup(ROOT)
lock, state = threading.Lock(), dict(busy=False, note='Ready.', files=[], source=None, error=None, started=0)
worker, lines, last = None, None, time.time()

def start():
    global worker, lines
    if worker and worker.poll() is None: return
    log = open(os.path.join(OUT, 'worker.log'), 'w', encoding='utf-8', errors='replace')
    worker = subprocess.Popen([ROOT + '/python_embeded/python.exe', '-s', '-u', os.path.join(HERE, 'worker.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, text=True, encoding='utf-8', env={**os.environ, 'FOOOCUS': ROOT + '/Fooocus', 'PYTHONIOENCODING': 'utf-8'}, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    lines = queue.Queue(); w, q = worker, lines
    def read():
        for l in w.stdout: q.put(l)
        q.put(None)
    threading.Thread(target=read, daemon=True).start()

def answer():
    l = lines.get()
    if l is None: raise RuntimeError('the model stopped; see build/paintapp/worker.log')
    return json.loads(l)

def paint(job):
    global last
    try:
        if not (worker and worker.poll() is None): state['note'] = 'Loading the model (up to a minute; longer if another paint job has the graphics card)...'; start(); answer()
        state['note'] = 'Painting...'; worker.stdin.write(json.dumps(job) + '\n'); worker.stdin.flush()
        while True:
            a = answer()
            if 'file' in a: state['files'].append(a); state['note'] = f"Painted {len(state['files'])} of {job['count']}..."
            elif 'note' in a: state['note'] = a['note']
            elif 'error' in a: raise RuntimeError(a['error'])
            else: break
        state['note'] = f"Done in {time.time() - state['started']:.0f} seconds."
    except Exception as e: state['error'] = str(e); state['note'] = 'It did not work.'
    last = time.time(); state['busy'] = False

def let_go():
    while True:
        time.sleep(10)
        with lock:
            if worker and worker.poll() is None and not state['busy'] and time.time() - last > IDLE: worker.stdin.close()

def num(d, k, lo, hi, default, kind=float):
    try: return kind(max(lo, min(hi, float(d.get(k, default)))))
    except (TypeError, ValueError): return default

def make(d):
    """Checks what the page sent and prepares the picture: about a megapixel, sides in steps of 64, nothing cut off."""
    prompt = str(d.get('prompt', '')).strip()[:4000]
    if not prompt: raise ValueError('Write a prompt first.')
    name = time.strftime('%m%d-%H%M%S'); job = dict(prompt=prompt, negative=str(d.get('negative', ''))[:4000], strength=num(d, 'strength', .05, 1, .5), outline=num(d, 'outline', 0, 1, .3), cfg=num(d, 'cfg', 1, 15, 5.0), steps=num(d, 'steps', 5, 60, 30, int),
                count=num(d, 'count', 1, 8, 3, int), seed=num(d, 'seed', 0, 2 ** 31, 6, int), name=name, out=OUT, source=None, width=num(d, 'width', 512, 1536, 1024, int) // 64 * 64, height=num(d, 'height', 512, 1536, 1024, int) // 64 * 64)
    job['model'] = d.get('model') if d.get('model') in models.installed('model') else None; job['loras'] = [(d['lora'], num(d, 'lora_weight', 0, 2, .8))] if d.get('lora') in models.installed('lora') else []
    if d.get('image'):
        im = Image.open(io.BytesIO(base64.b64decode(str(d['image']).split(',', 1)[-1]))); im.load(); pixel = im.width * im.height < 200 * 200; im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (108, 132, 96, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
        k = (1024 * 1024 / (im.width * im.height)) ** .5; w, h = (max(512, min(1792, round(s * k / 64) * 64)) for s in im.size); k = min(w / im.width, h / im.height); small = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BICUBIC if pixel else Image.LANCZOS)
        full = Image.new('RGB', (w, h), im.getpixel((0, 0))); full.paste(small, ((w - small.width) // 2, (h - small.height) // 2)); job['source'] = os.path.join(OUT, name + '_source.png'); full.save(job['source'])
    return job

class Page(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, kind, body):
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
    def js(self, code, **k): self.send(code, 'application/json', json.dumps(k).encode())
    def ours(self): return self.headers.get('Host') in (f'127.0.0.1:{PORT}', f'localhost:{PORT}')     # no other site's page may ask
    def do_GET(self):
        if not self.ours(): return self.js(403, error='no')
        p = self.path.split('?')[0]
        if p == '/': return self.send(200, 'text/html; charset=utf-8', open(os.path.join(HERE, 'page.html'), 'rb').read())
        if p == '/state': return self.js(200, **state, seconds=round(time.time() - state['started']) if state['busy'] else 0)
        if p == '/models': return self.js(200, models=models.installed('model'), loras=models.installed('lora'), download=models.dl)
        f = os.path.join(OUT, os.path.basename(p))
        if p.startswith('/out/') and f.endswith('.png') and os.path.isfile(f): return self.send(200, 'image/png', open(f, 'rb').read())
        self.js(404, error='not found')
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if not self.ours() or self.headers.get('Content-Type') != 'application/json' or self.path not in ('/paint', '/look', '/fetch', '/stop'): return self.js(403, error='no')
        if n > 60_000_000: return self.js(413, error='That picture is too large (40 MB at most).')
        body = self.rfile.read(n)
        if self.path != '/paint':
            try:
                d = json.loads(body or b'{}')
                if self.path == '/look': return self.js(200, **models.look(d.get('name', '')))
                if self.path == '/fetch': models.fetch(d.get('name', ''), str(d.get('file', '')))
                else: models.stop.set()
                return self.js(200, ok=True)
            except ValueError as e: return self.js(400, error=str(e))
            except Exception as e: return self.js(400, error=f'That did not work ({type(e).__name__}).')
        with lock:
            if state['busy']: return self.js(409, error='Still painting the last one.')
            try: job = make(json.loads(body))
            except ValueError as e: return self.js(400, error=str(e))
            except Exception: return self.js(400, error='That file is not a picture I can read.')
            state.update(busy=True, note='Starting...', files=[], error=None, started=time.time(), source=os.path.basename(job['source']) if job['source'] else None)
        threading.Thread(target=paint, args=(job,), daemon=True).start(); self.js(200, ok=True)

if __name__ == '__main__':
    try: srv = ThreadingHTTPServer(('127.0.0.1', PORT), Page)
    except OSError: print('It is running already.'); webbrowser.open(f'http://127.0.0.1:{PORT}/'); sys.exit()
    threading.Thread(target=let_go, daemon=True).start(); print(f'Paint app: http://127.0.0.1:{PORT}/   (close this window to stop it)', flush=True)
    if '--quiet' not in sys.argv: webbrowser.open(f'http://127.0.0.1:{PORT}/')
    try: srv.serve_forever()
    finally:
        if worker and worker.poll() is None: worker.stdin.close()
