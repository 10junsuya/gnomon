"""회사 상황 장부를 만들어 public/jb/ 에 넣어요.
python3 tools/projb/make.py            모든 회사 (3분기 장부 + 앞선 사업보고서에서 회사가 한 말)
python3 tools/projb/make.py 010130     몇 곳만 (index.js 는 있던 것에 고쳐 넣어요)
원문은 FILINGS 폴더(<종목코드>.txt.gz), 공시는 data-events-doc-kr, 1년 전 숫자는 public/prokr.js 에서 읽어요. 바깥으로 나가는 요청은 없어요.
쓰기 전에 모든 금액을 원문 줄과 다시 맞추고, 하나라도 안 맞는 줄은 빼요. 회사 수가 앞보다 5% 넘게 줄면 아무것도 바꾸지 않아요.
분기가 바뀌면 ledger.py 의 period() 를 고쳐요."""
import sys, os, json, subprocess, gzip, time, tempfile, shutil, collections, re, multiprocessing
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import ledger, ev; from ledger import B; from check import run
OUT = os.environ.get('JBOUT') or os.path.join(H, '../../public/jb'); FIL = os.environ.get('FILINGS', '/tmp/filings-kr'); git = lambda *a: subprocess.run(['git', '-C', ev.G, *a], capture_output=True).stdout
BOX = ('move', 'where', 'tie', 'why', 'near')
def codes(): return sorted(f[:6] for f in os.listdir(FIL) if f.endswith('.txt.gz'))
def filing(c, p, k=0):
    s = gzip.open(f'{FIL}/{c}.txt.gz', 'rt', encoding='utf-8', errors='replace').read(); i = s.find('\n=== ', 10)
    if k and i < 0: raise ValueError('사업보고서 원문이 없어요')
    open(p, 'w').write(s[i + 1:] if k else s[:i] if i > 0 else s)
def one(c, p, year=None):
    """장부 하나. 금액을 원문과 다시 맞춰 안 맞는 줄은 빼요"""
    z = ledger.P.get('fy', {}).get(c)
    if z and (year or 'off' in z or z['m'] == 9): return None, 0, 0   # 결산 달이 다르면 한 해나 아홉 달이라는 말이 틀려요
    if c in ledger.P.get('cur', {}): return None, 0, 0   # 원이 아닌 돈
    filing(c, p, 1 if year else 0); J = B(c, p, year).run()
    if 'fail' in J: return None, 0, 0
    n, bad = run(J, p); ids = {b[0] for b in bad}
    for k in BOX: J[k] = [x for x in J[k] if x['id'] not in ids]
    if c in ledger.P.get('bas', {}): J['bas'] = ledger.P['bas'][c]   # 별도에서 연결로 바뀐 곳
    if c in ledger.P.get('own', []): J['own'] = 1   # 연결을 더 안 내는 곳: 앞 숫자와 다른 것은 고쳐 적은 것이 아니에요
    if z:   # 쌓인 숫자가 1월부터가 아니라 사업연도 첫 달부터예요
        w = f"{z['m'] % 12 + 1}~9월"; q = lambda x: {k: (v if k in ('src', 'q') else q(v)) for k, v in x.items()} if isinstance(x, dict) else [q(v) for v in x] if isinstance(x, list) else x.replace('1~9월', w) if isinstance(x, str) else x
        J = {k: v if k == 'q' else q(v) for k, v in J.items()}
    return J, n, len(ids)
def flags(J):
    """찾기가 쓰는 표지"""
    f = {}; w = {x['k']: x for x in J['where'] if x['of'] == 'ni'}; top = max([abs(x['d']) for x in w.values()] or [0])
    if w.get('환율') and abs(w['환율']['d']) >= .5 * top: f['fx'] = w['환율']['d']
    if any('고쳐' in m['t'] for m in J['move']): f['redo'] = 1
    for x in J['tie']:
        if x['k'] == 'clash': f['opni' if x['of'] == 'ni' else x['of']] = 1
    if any(re.search(r'월에 산 |넘겨받은', x['t']) and ('글로' in x['grade'] or re.search(r'넘겨받은 (?:재고|매출채권)', x['t'])) for x in J['why']): f['acq'] = 1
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
def nopast(x, con):
    """손익계산서의 머리가 '3개월 | 누적' 한 벌뿐인가. 새로 세운 회사라 1년 전 칸이 없는데 누적을 1년 전으로 읽었다 (삼성에피스홀딩스, 삼양바이오팜, 네오뷰, 한화머시너리앤서비스홀딩스)"""
    m = re.search(rf"(?ms)^## {'2' if con else '4'}-\d+\. [^\n]*손익계산서[^\n]*\n(.*?)(?=^## |\Z)", x); h = m[1][:1500] if m else ''; i = h.find('3개월'); return i >= 0 and '누적' in h and h[h.rfind('\n', 0, i) + 1:(h + '\n').find('\n', i)].count('3개월') == 1
def work(a):
    """한 회사. → (코드, 글, 찾기 표지, 금액 수, 뺀 줄, 사업보고서 없이, 못 만든 까닭)"""
    c, tmp = a; p = f'{tmp}/{c}.txt'; no = 0
    try:
        if c not in ledger.P['co']: return c, '', {}, 0, 0, 0, '재무 자료 없음'
        if nopast(open(p, errors='ignore').read(), ledger.P['co'][c][3] == '연결'): return c, '', {}, 0, 0, 0, '1년 전 칸이 없는 새 회사'
        J, n, b = one(c, p)
        if not J: return c, '', {}, 0, 0, 0, '손익계산서 등식이 안 풀림'
        try: A, *_ = one(c, p, int(ledger.LQ[:4]) - 1); A and past(J, A)
        except Exception: no = 1
        return c, json.dumps(J, ensure_ascii=False, separators=(',', ':')), flags(J), n, b, no, ''
    except Exception as e: return c, '', {}, 0, 0, 0, type(e).__name__ + ' ' + str(e)[:60]
    finally:
        if os.path.exists(p): os.remove(p)
def main(sel):
    C = sel or codes(); tmp = tempfile.mkdtemp(dir='/dev/shm' if os.path.isdir('/dev/shm') else None); W = {}; IDX = {}; st = collections.Counter(); skip = []; t0 = time.time()
    with multiprocessing.Pool(min(2, len(C))) as pool:
        for c, s, f, n, b, no, why in pool.imap(work, [(c, tmp) for c in C], 8):
            if why: skip.append((c, why)); continue
            st['금액'] += n; st['뺀 줄'] += b; st['사업보고서 없이'] += no; W[c] = s; IDX[c] = f
    shutil.rmtree(tmp); os.makedirs(OUT, exist_ok=True); old = [f[:-3] for f in os.listdir(OUT) if f[0].isdigit()]
    if not sel and len(W) < .95 * len(old): sys.exit(f'멈춤: 앞에는 {len(old)}곳인데 이번에는 {len(W)}곳이에요. 바꾸지 않았어요. {skip[:8]}')
    ip = OUT + '/index.js'
    if sel and os.path.exists(ip): IDX = {**json.loads(open(ip).read().split('=', 1)[1]), **IDX}
    for c, s in W.items(): open(f'{OUT}/{c}.js', 'w').write(f'(window.PROJB=window.PROJB||{{}})["{c}"]={s}')
    if not sel:
        for c in set(old) - set(W): os.remove(f'{OUT}/{c}.js')
    open(ip, 'w').write('window.PROJBI=' + json.dumps(IDX, ensure_ascii=False, separators=(',', ':')))
    if not os.environ.get('JBOUT'): open(H + '/../../src/jbidx.js', 'w').write('// tools/projb/make.py 가 만든다. 상황 장부가 있는 회사\nexport const JBED = new Set((\'' + ' '.join(sorted(IDX)) + '\').split(\' \'));\n')
    print(f"{len(W)}곳, 한 곳 {sum(len(s.encode()) for s in W.values()) / max(1, len(W)) / 1024:.1f}KB, {time.time() - t0:.0f}초", dict(st)); print('못 만든 곳', len(skip), dict(collections.Counter(w for _, w in skip).most_common(6)), skip[:20])
if __name__ == '__main__': main(sys.argv[1:])
