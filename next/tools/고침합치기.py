"""검사하는 사람이 /tmp/fix/<기호>.json 에 쓴 [지금 조각, 바꿀 조각] 을 고침.json 에 합쳐요. 같은 조각은 새것으로 바꿔요."""
import json, glob, os, pathlib
P = pathlib.Path(__file__).parent/'고침.json'; D = json.loads(P.read_text()); n = 0
for f in sorted(glob.glob('/tmp/fix/*.json')):
    t = os.path.basename(f)[:-5]; a = json.load(open(f)); old = {x[0] for x in a}; D[t] = [x for x in D.get(t, []) if x[0] not in old]+a; n += len(a)
P.write_text(json.dumps(D, ensure_ascii=False, indent=1)); print(len(D)-1, '곳', n, '개')
