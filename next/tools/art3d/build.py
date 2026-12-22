"""입체 도면 모듈들을 모아 art3d.json 으로: python3 build.py   MAP 이 없는 모듈은 같은 그림 이름을 덮어써요"""
import json, importlib, pathlib
ART, MAP = {}, {}
for m in sorted(p.stem for p in pathlib.Path(__file__).parent.glob('*.py') if p.stem not in ('hlr', 'sheet', 'build')):
    x = importlib.import_module(m); assert not set(x.A) & set(ART), m; ART.update(x.A); [MAP.setdefault(t, {}).update(v) for t, v in getattr(x, 'MAP', {}).items()]
used = {k for v in MAP.values() for k in v.values()}; assert len(used) == sum(map(len, MAP.values())), '같은 그림을 두 번 썼어요'
ART = {k: f'<g class="x3">{v}</g>' for k, v in ART.items()}
out = pathlib.Path(__file__).parent.parent/'art3d.json'; out.write_text(json.dumps({'art': ART, 'map': MAP}, ensure_ascii=False)); print(len(ART), out.stat().st_size)
