"""입체 도면 모듈들을 모아 art3d.json 으로: python3 build.py   MAP 이 없는 모듈은 같은 그림 이름을 덮어써요"""
import json, os, importlib, pathlib, hashlib, pickle, tempfile, types
# 한 번 그린 모듈은 글이 안 바뀌었으면 다시 안 그려요 (선 가리기 계산이 오래 걸려요)
HERE = pathlib.Path(__file__).parent; CACHE = pathlib.Path(tempfile.gettempdir())/'art3d-cache'; CACHE.mkdir(exist_ok=True)
BASE = (HERE/'hlr.py').read_bytes()
def load(m):
    src = (HERE/f'{m}.py').read_bytes(); other = b''.join((HERE/f'{o}.py').read_bytes() for o in sorted(p.stem for p in HERE.glob('*.py')) if o not in (m, 'hlr', 'build', 'sheet') and (f'import {o}' in src.decode() or f'from {o} ' in src.decode()))
    f = CACHE/(m + '-' + hashlib.sha1(BASE + src + other).hexdigest()[:16])
    if f.exists(): a, p = pickle.loads(f.read_bytes()); return types.SimpleNamespace(A=a, MAP=p)
    x = importlib.import_module(m); f.write_bytes(pickle.dumps((dict(x.A), dict(getattr(x, 'MAP', {}))))); return x
ART, MAP = {}, {}
for m in sorted(p.stem for p in pathlib.Path(__file__).parent.glob('*.py') if p.stem not in ('hlr', 'sheet', 'build', *os.environ.get('ART_SKIP', '').split(','))):   # ART_SKIP=그리는 중인 모듈
    x = load(m); assert not set(x.A) & set(ART), m; ART.update(x.A); [MAP.setdefault(t, {}).update(v) for t, v in getattr(x, 'MAP', {}).items()]
used = {k for v in MAP.values() for k in v.values()}; assert len(used) == sum(map(len, MAP.values())), '같은 그림을 두 번 썼어요'
ART = {k: f'<g class="x3">{v}</g>' for k, v in ART.items()}
out = pathlib.Path(__file__).parent.parent/'art3d.json'; out.write_text(json.dumps({'art': ART, 'map': MAP}, ensure_ascii=False)); print(len(ART), out.stat().st_size)
