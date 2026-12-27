"""Models for paintapp.py: what is installed, what a Hugging Face page offers, and fetching it. Only .safetensors (other formats can run code), and only what the engine can use: SDXL models in one file, and SDXL LoRAs (small add-ons for a style or a person).
The kind is read from the file's header before anything is fetched; the finished file is compared with the checksum Hugging Face gives."""
import hashlib, json, os, re, shutil, struct, threading, time, urllib.error, urllib.parse, urllib.request
HUB = os.environ.get('HF_HUB', 'https://huggingface.co'); AGENT = {'User-Agent': 'paint-app'}; KEEP = 5e9                    # bytes that stay free on the drive
FOLDER = {}; dl = dict(busy=False, name=None, got=0, size=0, note='', error=None); stop = threading.Event(); guard = threading.Lock()

def setup(root):
    m = os.path.join(root, 'Fooocus', 'models'); FOLDER.update(model=os.path.join(m, 'checkpoints'), lora=os.path.join(m, 'loras'))
def installed(kind): return sorted((f for f in os.listdir(FOLDER[kind]) if f.endswith('.safetensors')), key=str.lower) if os.path.isdir(FOLDER[kind]) else []

def ask(url, first=None):
    r = urllib.request.Request(url, headers={**AGENT, **({'Range': f'bytes={first[0]}-{first[1]}'} if first else {})})
    try: return urllib.request.urlopen(r, timeout=30)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403): raise ValueError('Hugging Face does not give this one out without an account (or it does not exist). Download it in your browser and put it into the folder ' + FOLDER['model'])
        raise ValueError('Hugging Face has no such model or file.' if e.code == 404 else f'Hugging Face answered with error {e.code}.')
    except urllib.error.URLError: raise ValueError('Hugging Face cannot be reached. Is the internet connection up?')

def parse(text):
    """owner/name, or a link to the model's page or to one file."""
    t = str(text).strip(); m = re.match(r'(?:https?://)?(?:www\.)?(?:huggingface\.co|hf\.co)/(.+)$', t); t = (m.group(1) if m else t).split('?')[0].split('#')[0].strip('/')
    m = re.fullmatch(r'([\w.-]+/[\w.-]+)(?:/(?:blob|resolve|tree)/([\w.-]+)(?:/(.+))?)?', t)
    if not m or '..' in t: raise ValueError('Write it as owner/name, or paste the link of the page on huggingface.co.')
    return m.group(1), m.group(2) or 'main', urllib.parse.unquote(m.group(3)) if m.group(3) else None

def address(repo, rev, file): return f'{HUB}/{repo}/resolve/{rev}/{urllib.parse.quote(file)}'

def kind(repo, rev, file):
    """('model' | 'lora' | None, why not)"""
    with ask(address(repo, rev, file), (0, 7)) as r: n = struct.unpack('<Q', r.read(8))[0]
    if not 2 < n < 30_000_000: return None, 'not a proper safetensors file'
    with ask(address(repo, rev, file), (8, 7 + n)) as r: h = json.loads(r.read(n))
    h.pop('__metadata__', None); ks = list(h)
    if sum('lora' in k.lower() for k in ks) > len(ks) / 2: return ('lora', '') if any(2048 in v.get('shape', []) for v in h.values()) else (None, 'a LoRA for another kind of model, not SDXL')
    if any(k.startswith('conditioner.embedders.1.') for k in ks) and any(k.startswith('model.diffusion_model.') for k in ks): return 'model', ''
    if any(k.startswith('cond_stage_model.') for k in ks): return None, 'an older Stable Diffusion model (1.5 or 2), not SDXL'
    return None, 'only a part of a model, or another kind (Flux, SD3, video...)'

def look(text):
    repo, rev, one = parse(text)
    with ask(f'{HUB}/api/models/{repo}/revision/{rev}?blobs=true') as r: info = json.loads(r.read(20_000_000))
    fs = [s for s in info.get('siblings', []) if s['rfilename'].endswith('.safetensors') and (one is None or s['rfilename'] == one or s['rfilename'].startswith(one + '/'))]
    if not fs: raise ValueError('There is no .safetensors file on that page, so the app cannot use it.')
    fs.sort(key=lambda s: ('/' in s['rfilename'], -(s.get('size') or 0))); out = []
    for s in fs[:12]:
        k, why = kind(repo, rev, s['rfilename']); out.append(dict(file=s['rfilename'], size=s.get('size') or 0, kind=k, why=why, have=bool(k) and os.path.exists(target(k, repo, s['rfilename']))))
    return dict(repo=repo, rev=rev, files=out, more=max(0, len(fs) - 12), license=(info.get('cardData') or {}).get('license_name') or (info.get('cardData') or {}).get('license') or 'not stated', page=f'https://huggingface.co/{repo}')

def target(k, repo, file):
    base = re.sub(r'[^\w.-]', '_', os.path.basename(file)); plain = base.lower() in ('model.safetensors', 'pytorch_lora_weights.safetensors', 'lora.safetensors', 'diffusion_pytorch_model.safetensors')
    return os.path.join(FOLDER[k], (repo.split('/')[1] + '_' if plain else '') + base)

def fetch(text, file):
    """Checks everything again (the page only sends names) and starts the download."""
    repo, rev, _ = parse(text)
    with ask(f'{HUB}/api/models/{repo}/revision/{rev}?blobs=true') as r: info = json.loads(r.read(20_000_000))
    s = next((s for s in info.get('siblings', []) if s['rfilename'] == file and file.endswith('.safetensors')), None)
    if not s: raise ValueError('That file is not on the page.')
    k, why = kind(repo, rev, file); size = s.get('size') or 0; sha = (s.get('lfs') or {}).get('sha256')
    if not k: raise ValueError('The app cannot use this file: ' + why + '.')
    to = target(k, repo, file)
    if os.path.exists(to): raise ValueError('That one is installed already.')
    free = shutil.disk_usage(FOLDER[k]).free
    if free - size < KEEP: raise ValueError(f'Not enough room: it needs {size / 1e9:.1f} GB, the drive has {free / 1e9:.1f} GB free.')
    with guard:
        if dl['busy']: raise ValueError('Another download is still running.')
        dl.update(busy=True, name=os.path.basename(to), got=0, size=size, note='Downloading', error=None); stop.clear()
    threading.Thread(target=run, args=(address(info.get('sha') and repo or repo, info.get('sha') or rev, file), to, size, sha), daemon=True).start()

def run(url, to, size, sha):
    part, h = to + '.part', hashlib.sha256()
    try:
        with ask(url) as r, open(part, 'wb') as f:
            while True:
                b = r.read(1 << 20)
                if not b: break
                if stop.is_set(): raise ValueError('Download stopped.')
                f.write(b); h.update(b); dl['got'] += len(b)
                if size and dl['got'] > size: raise ValueError('The file is larger than Hugging Face said; not installed.')
        if size and dl['got'] != size: raise ValueError('The download broke off. Try it again.')
        if sha and h.hexdigest() != sha: raise ValueError('The file does not match its checksum; not installed.')
        os.replace(part, to); dl['note'] = 'Installed'
    except Exception as e: dl.update(error=str(e) or type(e).__name__, note='')
    finally:
        if os.path.exists(part): os.remove(part)
        dl['busy'] = False
