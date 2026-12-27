#!/usr/bin/env python3
"""지난해 4분기를 셈할 때 어느 1~9월을 빼야 하는지 원문으로 정한다 → q4basis.json. prokr.py 의 prior() 가 쓴다.
회사가 이번 보고서에서 지난해 1~9월을 다시 적었을 때(사업을 판 뒤 등) 사업보고서의 한 해가 옛 기준이면 옛 1~9월을, 새 기준이면 새 1~9월을 빼야 한다. 앞뒤 분기와 이어지는지로 짐작하면 매출이 갑자기 뛴 회사에서 틀린다(펄어비스 955억을 1,610억으로)
자 셋, 앞의 것이 먼저: ① 영업(잠정)실적 공시의 (한 해 - 4분기) = 그때의 1~9월 ② 공시에 적힌 4분기 값 하나 ③ 3분기보고서 요약재무정보가 2025년 한 해를 사업보고서와 다르게 적었으면 사업보고서는 옛 기준
{종목: {칸: {q4: 4분기, b: 옛|새|사이, m: 최근 1년 또는 없음, w: 어느 자, no: 접수번호}}} 억 원.  python3 q4basis.py"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audit'))
import base as B
def main():
    F = B.Fin(); Y = json.load(open(B.N + '/tools/prior-year.json')); out = {}; cnt = {}
    for t, v in F.co.items():
        z = Y.get(t, {}); y5, q3 = z.get('2025', {}), z.get('q3', {})
        if t in F.P['fy'] or not y5 or not q3: continue
        con = '연결' if v[3] == '연결' else '별도'; x4 = S4 = None
        for k in ('rev', 'op', 'ni'):
            n = [F.g(t, f'2025Q{i}', k) for i in (1, 2, 3)]; q = q3.get(k) or []
            if k not in y5 or None in n or len(q) < 4 or abs(q[3] - sum(n)) <= max(1, .01 * abs(sum(n))): continue
            if x4 is None: x4 = (B.prelim(t).get('2025Q4') or {}).get(con) or {}; S4 = B.summary(B.text(t), con == '연결')
            Yv, n0, n1 = y5[k][0], sum(n), q[3]; old, new = Yv - n0, Yv - n1; near = lambda a, b, r=.01: abs(a - b) <= max(1, r * abs(b)); tr, cum = x4.get(k), x4.get('cum', {}).get(k); s = S4.get(k)
            s = s[1] if s and near(s[0], q[1], .005) and not near(s[1], n1, .001) else None; e = None
            if tr and tr[2] == '당기실적' and cum is not None and near(cum, Yv, .01): im = cum - tr[0]; e = (Yv - im, '옛' if near(im, n0) else '새' if near(im, n1) else '사이', '잠정실적의 1~9월', tr[1])
            elif tr and near(tr[0], old, .02) != near(tr[0], new, .02): e = (old, '옛', '잠정실적의 4분기', tr[1]) if near(tr[0], old, .02) else (new, '새', '잠정실적의 4분기', tr[1])
            elif s is not None and not near(s, Yv, .005): e = (old, '옛', '요약재무정보', z.get('no', ''))
            if not e:
                if k == 'rev' and s is not None: out.setdefault(t, {})['same'] = 1   # 요약재무정보의 한 해가 사업보고서와 같다: 새 기준일 때가 많아(잠정실적으로 가린 곳에서 29 가운데 21) 앞뒤와도 이어지면 새 기준으로 본다
                continue
            m = q[1] + e[0] if e[1] == '새' else q[1] + s - n1 if s is not None and not near(s, Yv, .005) else q[1] + new if abs(old - new) <= max(3, .03 * abs(q[1] + new)) else None   # 두 기준의 차이가 최근 1년의 3%도 안 되면 새 기준으로 셈한 값을 쓴다
            out.setdefault(t, {})[k] = {'q4': round(e[0], 2), 'b': e[1], 'w': e[2], 'no': e[3], **({} if m is None else {'m': round(m, 1)})}; cnt[e[1], e[2]] = cnt.get((e[1], e[2]), 0) + 1
    json.dump(out, open(B.N + '/tools/q4basis.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('4분기 기준을 원문으로 정한 회사', len(out), cnt)
if __name__ == '__main__': main()
