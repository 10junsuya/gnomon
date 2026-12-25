// 실적 발표 준비, 내 숫자: 엑셀 파일에서 읽기. 파일은 이 브라우저 안에서만 읽고 밖으로 보내지 않는다
// 줄 이름과 셈으로 고르고(proxl.js), 자신 없는 칸은 비워 두고 사람이 고른다
import {useState} from 'react';
import {readBook, tooFar, SHEET} from './proxl';

const LIM = 20e6, KR = '\uFFFD';
/* .xlsx 는 압축 묶음이라 브라우저의 DecompressionStream 으로 푼다 */
async function unzip(buf) {
  const dv = new DataView(buf), u8 = new Uint8Array(buf), td = new TextDecoder(); let e = buf.byteLength - 22; while (e >= 0 && dv.getUint32(e, true) !== 0x06054b50) e--; if (e < 0) throw new Error('엑셀 파일이 아니에요');
  const n = dv.getUint16(e + 10, true), files = {}; let p = dv.getUint32(e + 16, true);
  for (let i = 0; i < n && dv.getUint32(p, true) === 0x02014b50; i++) { const nl = dv.getUint16(p + 28, true), xl = dv.getUint16(p + 30, true), cl = dv.getUint16(p + 32, true); files[td.decode(u8.subarray(p + 46, p + 46 + nl)).replace(/^\//, '')] = {m: dv.getUint16(p + 10, true), cs: dv.getUint32(p + 20, true), us: dv.getUint32(p + 24, true), off: dv.getUint32(p + 42, true)}; p += 46 + nl + xl + cl; }
  return async name => { const f = files[name]; if (!f) return ''; if (f.us > 60e6) throw new Error('시트가 너무 커요'); const st = f.off + 30 + dv.getUint16(f.off + 26, true) + dv.getUint16(f.off + 28, true), raw = u8.subarray(st, st + f.cs); return f.m === 0 ? td.decode(raw) : td.decode(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); };
}
const all = (el, n) => [...el.getElementsByTagNameNS('*', n)], words = el => all(el, 't').filter(t => t.parentNode.localName !== 'rPh').map(t => t.textContent).join('');
async function xlsx(buf) {
  const read = await unzip(buf), xml = async f => new DOMParser().parseFromString(await read(f) || '<x/>', 'application/xml'), ss = all(await xml('xl/sharedStrings.xml'), 'si').map(words), rel = Object.fromEntries(all(await xml('xl/_rels/workbook.xml.rels'), 'Relationship').map(r => [r.getAttribute('Id'), r.getAttribute('Target').replace(/^\/?(xl\/)?/, 'xl/')])), out = [];
  for (const s of all(await xml('xl/workbook.xml'), 'sheet').slice(0, 30)) {
    if (/hidden/i.test(s.getAttribute('state') || '')) continue; const id = [...s.attributes].find(a => a.localName === 'id' && a.name !== 'sheetId')?.value, rows = [];
    for (const r of all(await xml(rel[id]), 'row').slice(0, 5000)) { const row = []; let ci = 0;
      for (const c of all(r, 'c')) { const ref = c.getAttribute('r'); if (ref) { ci = 0; for (const ch of ref.replace(/\d+/g, '')) ci = ci * 26 + ch.charCodeAt(0) - 64; ci--; } const t = c.getAttribute('t'), raw = all(c, 'v')[0]?.textContent ?? ''; if (ci < 60) row[ci] = t === 's' ? ss[+raw] || '' : t === 'inlineStr' ? words(c) : t === 'str' ? raw : t === 'e' || t === 'b' ? '' : raw === '' ? '' : +raw; ci++; }
      rows.push(Array.from(row, x => x ?? '')); }
    if (rows.some(r => r.some(x => x !== ''))) out.push({name: s.getAttribute('name') || '시트', rows}); }
  return out;
}
export function csv(text) { const sep = text.includes('\t') ? '\t' : ',', rows = [[]]; let cur = '', q = false; for (let i = 0; i < text.length && rows.length < 5000; i++) { const ch = text[i]; if (q) { if (ch === '"') { if (text[i + 1] === '"') { cur += ch; i++; } else q = false; } else cur += ch; } else if (ch === '"') q = true; else if (ch === sep) { rows.at(-1).push(cur.trim()); cur = ''; } else if (ch === '\n') { rows.at(-1).push(cur.trim()); cur = ''; rows.push([]); } else if (ch !== '\r') cur += ch; } rows.at(-1).push(cur.trim()); return [{name: '파일', rows}]; }
export async function openFile(f) {
  if (f.size > LIM) throw new Error('파일이 20MB보다 커요'); const ext = f.name.toLowerCase().split('.').pop(); if (ext === 'xls') throw new Error('옛 형식(.xls)은 읽지 못해요. 엑셀에서 .xlsx로 저장해 주세요');
  const buf = await f.arrayBuffer(); if (ext === 'xlsx' || ext === 'xlsm') return xlsx(buf); const a = new TextDecoder().decode(buf); return csv(a.includes(KR) ? new TextDecoder('euc-kr').decode(buf) : a);   // 엑셀이 저장한 CSV 는 옛 한글 글자표일 때가 많다
}

const UN = [['원', 1], ['천 원', 1e3], ['백만 원', 1e6], ['억 원', 1e8], ['십억 원', 1e9]], say = v => (v == null ? '' : `${v < 0 ? '−' : ''}${Math.abs(v).toLocaleString('ko-KR', {maximumFractionDigits: 2})}`);

export function XlOpen({on, bad, fs, past}) {
  const go = async e => { const f = e.target.files?.[0]; e.target.value = ''; if (!f) return; try { const B = readBook(await openFile(f), {fs, past}); if (!Object.keys(B.pick).length) throw new Error('아는 항목이 든 시트를 찾지 못했어요. 줄 이름과 숫자가 한 시트에 있는지 봐 주세요'); on({file: f.name, ...B, ok: false, col: Object.fromEntries(B.L.map((x, i) => [i, x.col])), mul: Object.fromEntries(B.L.map((x, i) => [i, x.mul]))}); bad(''); } catch (x) { bad(`${f.name} 파일을 열지 못했어요. ${/[가-힣]/.test(x?.message) ? x.message : '파일이 잠겨 있거나 깨졌을 수 있어요'}.`); } };
  return <label className="open xlf">엑셀 파일 열기<input type="file" accept=".xlsx,.xlsm,.csv,.tsv,.txt,.xls" onChange={go} /></label>;
}
const FLOWS = ['rev', 'cogs', 'sga', 'op', 'ni', 'cfo', 'capex'];
export function XlRead({X, set, rows, put, u, mul, close, past, dec}) {
  const pick = (k, z) => set({...X, pick: {...X.pick, [k]: z}}), at = p => (p ? X.L[p.s].S.lines.find(l => l.i === p.i) : null);
  const val = k => { const p = X.pick[k]; if (!p || p.st === 'ask') return null; const c = X.col[p.s], m = X.mul[p.s], l = at(p); if (c < 0 || !(m > 0) || !l || l.v[c] == null) return null; return (['cogs', 'sga', 'capex'].includes(k) ? Math.abs(l.v[c]) : l.v[c]) * m / 1e8; };
  /* 같은 표가 두 시트에 있을 때(연결과 별도) 다른 시트로 바꾸기 */
  const mine = s => Object.keys(X.pick).filter(k => X.pick[k]?.s === s), twin = s => X.L.map((_, i) => i).filter(i => i === s || !mine(i).length && mine(s).filter(k => X.L[i].P[k]).length >= Math.max(1, mine(s).length * .6)), swap = (a, b) => set({...X, ok: X.L[b].basis === X.fs || !X.fs ? X.ok : false, seen: true, pick: {...X.pick, ...Object.fromEntries(mine(a).map(k => [k, X.L[b].P[k] ? {s: b, ...X.L[b].P[k]} : null]))}});
  const S = [...new Set(rows.map(r => X.pick[r[0]]?.s).filter(s => s != null))], ask = rows.filter(r => X.pick[r[0]]?.st === 'ask'), lost = rows.filter(r => !X.pick[r[0]]), wait = S.some(s => X.col[s] < 0 || !X.mul[s]), fx = S.some(s => X.mul[s] === 'fx'), got = rows.filter(r => val(r[0]) != null), shown = v => (v == null ? '' : say(+(v / mul(u)).toFixed(u === '억 원' ? 1 : u === '십억 원' ? 2 : 0)));
  /* 다른 기준의 시트를 쓰고 있나, 어느 쪽인지 모르는 시트가 둘인가, 1년 누적 열인가 */
  const off = X.fs ? S.filter(s => X.L[s].basis && X.L[s].basis !== X.fs) : [], both = !X.seen && X.twins.find(([a, b]) => S.includes(a) || S.includes(b)), flow = S.filter(s => FLOWS.some(k => X.pick[k]?.s === s && X.pick[k]?.st !== 'ask')), cum = flow.length > 0 && flow.every(s => (X.col[s] === X.L[s].col ? X.L[s].cum : /누적|누계|연간/.test(X.L[s].S.heads[X.col[s]] || ''))), mixd = !cum && flow.some(s => X.col[s] === X.L[s].col && X.L[s].cum), V = Object.fromEntries(got.map(r => [r[0], val(r[0])])), far = wait ? [] : tooFar(V, past, cum), stop = !got.length || wait || mixd || (off.length > 0 || !!both || far.length > 0 || cum && !dec) && !X.ok;
  return <div className="mn"><header><h2>{X.file}</h2><button type="button" className="tlink" onClick={close}>그만두기</button><button type="button" className="btn pri" disabled={stop} onClick={() => put(Object.fromEntries(got.map(r => [r[0], shown(val(r[0]))])), cum && dec)}>{got.length}칸 넣기</button></header>
    <div className="xls">{S.map(s => <p key={s}>{twin(s).length > 1 ? <label>시트 <select value={s} onChange={e => swap(s, +e.target.value)}>{twin(s).map(i => <option key={i} value={i}>{X.L[i].name}</option>)}</select></label> : <b>{X.L[s].name}</b>}<label>이번 숫자 <select value={X.col[s]} onChange={e => set({...X, col: {...X.col, [s]: +e.target.value}})}><option value="-1">열을 골라 주세요</option>{X.L[s].S.cols.map((c, i) => <option key={c} value={i}>{X.L[s].S.heads[i]}</option>)}</select></label><label>단위 <select value={X.mul[s]} onChange={e => set({...X, mul: {...X.mul, [s]: e.target.value === 'fx' ? 'fx' : +e.target.value}})}><option value="0">단위를 골라 주세요</option>{UN.map(([n, v]) => <option key={v} value={v}>{n}</option>)}{X.mul[s] === 'fx' && <option value="fx">외화</option>}</select></label>{X.L[s].guessed && X.mul[s] === X.L[s].mul && <span>단위가 안 적혀 있어 앞 분기 숫자와 크기를 견줘 골랐어요.</span>}</p>)}</div>
    {fx && <p className="warn">외화로 적힌 시트예요. 원화로 바꾼 표를 넣어 주세요.</p>}
    {off.length > 0 && <p className="warn" role="alert">{off.map(s => `“${X.L[s].name}”`).join(', ')} 시트는 {X.L[off[0]].basis} 숫자예요. 이 회사는 {X.fs} 기준으로 공시해요. {X.apart ? `${X.fs} 숫자가 든 파일을 열어 주세요.` : `위에서 ${X.fs} 시트로 바꿔 주세요.`}</p>}
    {both && !off.length && <p className="warn" role="alert">“{X.L[both[0]].name}”과 “{X.L[both[1]].name}” 시트에 같은 항목이 다른 숫자로 있어요. 어느 쪽이 {X.fs || '공시하는'} 숫자인지 적혀 있지 않아요. 위에서 시트를 확인해 주세요.</p>}
    {cum && <p className={dec ? 'tno' : 'warn'}>{dec ? '1년 누적 열이에요. 앞 세 분기를 빼서 4분기만 떼어 내요.' : '1년 누적 열이에요. 이 회사는 결산 달이 12월이 아니라서 4분기만의 열을 골라 주세요.'}</p>}{mixd && <p className="warn">어떤 시트는 1년 누적, 어떤 시트는 4분기 열이에요. 같은 기간으로 맞춰 주세요.</p>}
    {far.length > 0 && <p className="warn">{far.map(([n, r]) => `${n}이 앞 분기의 ${r >= 1 ? `${r.toFixed(r >= 10 ? 0 : 1)}배` : `${(r * 100).toFixed(r < .1 ? 1 : 0)}%`}`).join(', ')}예요. 단위나 열, 연결과 별도가 맞는지 확인해 주세요.</p>}
    {!wait && got.length > 0 && !mixd && (off.length > 0 || both || far.length > 0 || cum && !dec) && <p className="xok"><label><input type="checkbox" checked={!!X.ok} onChange={e => set({...X, ok: e.target.checked})} /> 확인했어요. 이대로 넣을게요</label></p>}
    <table><thead><tr><th scope="col">항목</th><th scope="col" className="xll">엑셀의 줄</th><th scope="col">{u}</th></tr></thead><tbody>{rows.map(([k, t]) => { const p = X.pick[k], sh = p ? p.s : X.used.find(s => X.L[s].kind.includes(SHEET(k))) ?? X.used[0], L = X.L[sh].S.lines, first = p?.st === 'ask' ? [p.i, ...p.alt] : []; return <tr key={k}><th scope="row"><label htmlFor={'xl-' + k}>{t}</label></th><td className="xll"><select id={'xl-' + k} className={p?.st === 'ask' ? 'todo' : ''} value={p && p.st !== 'ask' ? p.i : ''} onChange={e => pick(k, e.target.value === '' ? null : {s: sh, i: +e.target.value, st: 'me', alt: []})}><option value="">{p?.st === 'ask' ? '골라 주세요' : '넣지 않음'}</option>{first.length > 0 && <optgroup label="비슷한 줄">{L.filter(l => first.includes(l.i)).map(l => <option key={l.i} value={l.i}>{l.name}</option>)}</optgroup>}<optgroup label={X.L[sh].name}>{L.filter(l => !first.includes(l.i)).map(l => <option key={l.i} value={l.i}>{l.name}</option>)}</optgroup></select></td><td><b>{shown(val(k))}</b></td></tr>; })}</tbody></table>
    {wait && !fx && <p className="warn">위에서 이번 숫자가 든 열과 단위를 골라 주세요.</p>}{ask.length > 0 && <p className="tno">{ask.map(r => r[1]).join(', ')}: 비슷한 줄이 여럿이라 비워 뒀어요. 맞는 줄을 골라 주세요.</p>}{lost.length > 0 && <p className="tno">{lost.map(r => r[1]).join(', ')}: 줄을 찾지 못했어요.</p>}<p className="tno">파일은 이 컴퓨터의 브라우저 안에서만 읽어요.</p></div>;
}
