"""Downloads of the paint app against a stand-in for Hugging Face: python tests/paintapp_models.py"""
import hashlib, http.server, json, os, re, struct, sys, tempfile, threading, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'paintapp'))
def fake(names, dim, body):
    h = json.dumps({n: dict(dtype='F16', shape=[4, dim], data_offsets=[0, 8]) for n in names}).encode(); return struct.pack('<Q', len(h)) + h + b'x' * body
F = {'good.safetensors': fake(['lora_unet_a.lora_down.weight', 'lora_unet_a.lora_up.weight'], 2048, 3 << 20), 'bad.safetensors': fake(['lora_unet_a.lora_down.weight'], 2048, 1 << 20), 'old.safetensors': fake(['lora_unet_a.lora_down.weight'], 768, 99), 'slow.safetensors': fake(['lora_unet_b.lora_down.weight'], 2048, 6 << 20)}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        if '/api/' in s.path: b = json.dumps(dict(siblings=[dict(rfilename=n, size=len(d), lfs=dict(sha256='0' * 64 if n == 'bad.safetensors' else hashlib.sha256(d).hexdigest())) for n, d in F.items()])).encode()
        else:
            b = F[s.path.split('/')[-1]]; r = re.match(r'bytes=(\d+)-(\d+)', s.headers.get('Range') or '')
            if r: b = b[int(r[1]):int(r[2]) + 1]
        s.send_response(200); s.send_header('Content-Length', str(len(b))); s.end_headers()
        try:
            for i in range(0, len(b), 1 << 20):
                s.wfile.write(b[i:i + (1 << 20)])
                if 'slow' in s.path: time.sleep(.3)
        except OSError: pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); os.environ['HF_HUB'] = f'http://127.0.0.1:{srv.server_port}'
import models as m
def wait():
    while m.dl['busy']: time.sleep(.05)
with tempfile.TemporaryDirectory() as t:
    m.FOLDER.update(model=t, lora=t); m.fetch('a/b', 'good.safetensors'); wait(); assert m.dl['note'] == 'Installed' and open(t + '/good.safetensors', 'rb').read() == F['good.safetensors']
    try: m.fetch('a/b', 'good.safetensors'); assert 0
    except ValueError as e: assert 'already' in str(e)
    m.fetch('a/b', 'bad.safetensors'); wait(); assert 'checksum' in m.dl['error']
    try: m.fetch('a/b', 'old.safetensors'); assert 0
    except ValueError as e: assert 'not SDXL' in str(e)
    m.fetch('a/b', 'slow.safetensors'); time.sleep(.5); m.stop.set(); wait(); assert 'stopped' in m.dl['error']
    m.KEEP = 1e18
    try: m.fetch('a/b', 'slow.safetensors'); assert 0
    except ValueError as e: assert 'room' in str(e)
    assert os.listdir(t) == ['good.safetensors'], os.listdir(t)
print('all good')
