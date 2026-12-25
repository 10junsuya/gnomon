"""회사 상황 장부를 만들어 public/jb/ 에 넣어요.
python3 tools/projb/make.py            모든 회사 (3분기 장부 + 앞선 사업보고서에서 회사가 한 말)
python3 tools/projb/make.py 010130     몇 곳만 (index.js 는 있던 것에 고쳐 넣어요)
원문은 git 가지 data-filings-kr, 공시는 data-events-doc-kr, 1년 전 숫자는 public/prokr.js 에서 읽어요. 바깥으로 나가는 요청은 없어요.
쓰기 전에 모든 금액을 원문 줄과 다시 맞추고, 하나라도 안 맞는 줄은 빼요. 회사 수가 앞보다 5% 넘게 줄면 아무것도 바꾸지 않아요.
분기가 바뀌면 ledger.py 의 period() 를 고쳐요."""
import sys, os, json, subprocess, gzip, time, tempfile, shutil, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import ledger, ev; from ledger import B; from check import run
OUT = os.path.join(H, '../../public/jb'); git = lambda *a: subprocess.run(['git', '-C', ev.G, *a], capture_output=True).stdout
BOX = ('move', 'where', 'tie', 'why', 'near')
def codes(): return sorted(x.split('/')[-1][:6] for x in git('ls-tree', '-r', '--name-only', 'origin/data-filings-kr').decode().split() if x.endswith('.gz'))
def filing(c, p, k=0):
    s = gzip.decompress(git('show', f'origin/data-filings-kr:filings-kr/{c}.txt.gz')).decode(); i = s.find('\n=== ', 10)
    if k and i < 0: raise ValueError('사업보고서 원문이 없어요')
    open(p, 'w').write(s[i + 1:] if k else s[:i] if i > 0 else s)
def one(c, p, year=None):
    """장부 하나. 금액을 원문과 다시 맞춰 안 맞는 줄은 빼요"""
    filing(c, p, 1 if year else 0); J = B(c, p, year).run()
    if 'fail' in J: return None, 0, 0
    n, bad = run(J, p); ids = {b[0] for b in bad}
    for k in BOX: J[k] = [x for x in J[k] if x['id'] not in ids]
    return J, n, len(ids)
def flags(J):
    """찾기가 쓰는 표지"""
    f = {}; w = {x['k']: x for x in J['where'] if x['of'] == 'ni'}; top = max([abs(x['d']) for x in w.values()] or [0])
    if w.get('환율') and abs(w['환율']['d']) >= .5 * top: f['fx'] = w['환율']['d']
    if any('고쳐' in m['t'] for m in J['move']): f['redo'] = 1
    for x in J['tie']:
        if x['k'] == 'clash': f['opni' if x['of'] == 'ni' else x['of']] = 1
    if any('산 ' in x['t'] and ('글로' in x['grade'] or '넘겨받은' in x['t']) for x in J['why']): f['acq'] = 1
    w = sorted({x['of'] for x in J['why'] if x['kind'] == 'cause'})
    if w: f['why'] = w
    for k, n in (('halt', 'halt'), ('cancel', 'cut')):
        if any(e['k'] == k and e['hit'] > 0 for e in J['event']): f[n] = 1
    o = [[m['k'], 1 if m['cur'] > m['prev'] else -1] for m in J['move'] if m.get('odd') == 2 and '고쳐' not in m['t']]
    if o: f['odd'] = o
    return f
def past(J, A):
    """앞선 사업보고서에서 회사가 적은 까닭. 금액이 그 해 숫자와 맞은 말만"""
    no = A['doc']['R']['no']; X = [{'q': A['q'][:4], 'of': x['of'], 't': x['t'], 'pro': x['pro'][:2], 'src': [{**z, 'doc': no} for z in x['src'][:2]]} for x in A['why'] if x['grade'] == '회사 말' and x.get('fit') == 1][:3]
    if X: J['past'] = X; J['doc'][no] = A['doc']['R']
def main(sel):
    C = sel or codes(); tmp = tempfile.mkdtemp(dir='/dev/shm' if os.path.isdir('/dev/shm') else None); p = tmp + '/f.txt'; W = {}; IDX = {}; st = collections.Counter(); skip = []; t0 = time.time()
    for c in C:
        try:
            if c not in ledger.P['co']: skip.append((c, '재무 자료 없음')); continue
            J, n, b = one(c, p)
            if not J: skip.append((c, '손익계산서 등식이 안 풀림')); continue
            st['금액'] += n; st['뺀 줄'] += b
            try: A, *_ = one(c, p, int(ledger.LQ[:4]) - 1 if ledger.LQ[5] != '4' else int(ledger.LQ[:4]) - 1); A and past(J, A)
            except Exception as e: st['사업보고서 없이'] += 1
            W[c] = json.dumps(J, ensure_ascii=False, separators=(',', ':')); IDX[c] = flags(J)
        except Exception as e: skip.append((c, type(e).__name__ + ' ' + str(e)[:60]))
    shutil.rmtree(tmp); os.makedirs(OUT, exist_ok=True); old = [f[:-3] for f in os.listdir(OUT) if f[0].isdigit()]
    if not sel and len(W) < .95 * len(old): sys.exit(f'멈춤: 앞에는 {len(old)}곳인데 이번에는 {len(W)}곳이에요. 바꾸지 않았어요. {skip[:8]}')
    ip = OUT + '/index.js'
    if sel and os.path.exists(ip): IDX = {**json.loads(open(ip).read().split('=', 1)[1]), **IDX}
    for c, s in W.items(): open(f'{OUT}/{c}.js', 'w').write(f'(window.PROJB=window.PROJB||{{}})["{c}"]={s}')
    if not sel:
        for c in set(old) - set(W): os.remove(f'{OUT}/{c}.js')
    open(ip, 'w').write('window.PROJBI=' + json.dumps(IDX, ensure_ascii=False, separators=(',', ':')))
    open(H + '/../../src/jbidx.js', 'w').write('// tools/projb/make.py 가 만든다. 상황 장부가 있는 회사\nexport const JBED = new Set((\'' + ' '.join(sorted(IDX)) + '\').split(\' \'));\n')
    print(f"{len(W)}곳, 한 곳 {sum(len(s.encode()) for s in W.values()) / max(1, len(W)) / 1024:.1f}KB, {time.time() - t0:.0f}초", dict(st)); print('못 만든 곳', skip)
if __name__ == '__main__': main(sys.argv[1:])
