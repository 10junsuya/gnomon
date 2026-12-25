// 틀린 것 알리기: 보던 자리를 글로 적어 메일이나 복사로 넘긴다. 스스로 보내는 것은 없다
import {useRef, useState} from 'react';
import './prowrong.css';
const TO = 'team.gnomon.app@gmail.com', KIND = ['숫자가 원문과 달라요', '말이 이상해요', '빠진 것이 있어요', '그 밖에'];
const clean = s => (s || '').replace(/\s+/g, ' ').trim();
export function whereNow() {   // 지금 화면에서 회사, 탭, 오른쪽 칸 맨 위 글을 읽는다. 사용자가 적은 칸(textarea, input)은 읽지 않는다
  const q = s => clean(document.querySelector(s)?.textContent), side = document.querySelector('.term aside:last-of-type');
  const part = side ? [...side.querySelectorAll('h2, h3, .big, b, p')].filter(e => !e.closest('textarea, form')).slice(0, 5).map(e => clean(e.textContent)).filter(Boolean).join(' / ').slice(0, 160) : '';
  return {co: q('.term h1'), tab: clean(document.querySelector('.term main [role=tab][aria-selected=true], .term nav [aria-current]')?.textContent), part, url: (location.search + location.hash).slice(0, 200)};
}
export default function Wrong() {
  const box = useRef(null), [w, setW] = useState(null), [k, setK] = useState(0), [t, setT] = useState(''), [ok, setOk] = useState('');
  const open = () => { setW(whereNow()); setOk(''); setTimeout(() => box.current?.showModal(), 0); };
  const text = w && `[${KIND[k]}]\n회사: ${w.co}\n자리: ${w.part || w.tab}\n주소: ${w.url}\n\n${t}`;
  const copy = async () => { try { await navigator.clipboard.writeText(text); setOk('복사했어요'); } catch { setOk('복사하지 못했어요. 글을 직접 골라 복사해 주세요'); } };
  return <><button type="button" className="wrgo" onClick={open}>틀린 것 알리기</button>
    <dialog ref={box} className="wrg" aria-labelledby="wrg-t" onKeyDown={e => e.stopPropagation()}>{w && <form method="dialog">
      <h2 id="wrg-t">틀린 것 알리기</h2>
      <p className="wrw"><b>{w.co}</b> {w.part || w.tab}</p>
      <fieldset><legend>무엇이 틀렸나요</legend>{KIND.map((x, i) => <label key={x}><input type="radio" name="wrk" checked={k === i} onChange={() => setK(i)} />{x}</label>)}</fieldset>
      <label className="wrl" htmlFor="wrt">맞는 값이나 이상한 점</label><textarea id="wrt" rows="4" value={t} onChange={e => setT(e.target.value)} />
      <div className="wrb"><button type="submit" className="ghost">닫기</button><button type="button" className="ghost" onClick={copy}>글 복사하기</button><a className="go" href={`mailto:${TO}?subject=${encodeURIComponent('[노몬 데스크] ' + w.co + ' ' + KIND[k])}&body=${encodeURIComponent(text)}`}>메일로 보내기</a></div>
      {ok && <p role="status" className="wrs">{ok}</p>}
    </form>}</dialog></>;
}
