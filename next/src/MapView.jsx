// 산업 지도 한 장: public/maps/<이름>.js 를 따로 담아 붙인다. 앱 글꼴과 메뉴의 꾸밈이 지도와 섞이지 않게 한다
import {useEffect, useRef, useState} from 'react';
import {coHref, tickOf} from './find';

export default function MapView({k, name, deals}) {
  const box = useRef(null), [st, setSt] = useState('load');
  useEffect(() => {
    document.title = `${name} 산업 지도, 노몬`;
    const s = document.createElement('script'); s.src = `./maps/${k}.js`;
    s.onerror = () => setSt('fail');
    s.onload = () => {
      const D0 = window.document, M = window.GMAP, host = box.current; if (!host || host.shadowRoot) return;
      const root = host.attachShadow({mode: 'open'});
      if (k === 'space') D0.body.classList.add('mapsky');
      root.innerHTML = `<style>${M.css}\n:host{display:block}${k === 'space' ? '#rail{top:56px}' : ''}.golink{margin-left:12px;font-weight:600;color:#0b56c4;white-space:nowrap}</style><div class="mb ${M.cls}">${M.html}</div>`;
      const mb = root.querySelector('.mb'), D = D0, typing = e => /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName || '');
      const on = (t, f, o) => (/^key/.test(t) ? D.addEventListener(t, e => { if (!typing(e)) f(e); }, o) : /^(click|pointer|mouse|focus|input)/.test(t) ? root.addEventListener(t, f, o) : window.addEventListener(t, f, o));
      const hd = root.appendChild(D.createElement('div')); hd.hidden = true;
      const doc = {nodeType: 9, head: hd, get activeElement() { return root.activeElement; }, querySelector: q => root.querySelector(q), querySelectorAll: q => root.querySelectorAll(q), getElementById: i => root.getElementById(i), createTextNode: x => D.createTextNode(x), createDocumentFragment: () => D.createDocumentFragment(), createElement: n => D.createElement(n), createElementNS: (a, b) => D.createElementNS(a, b), addEventListener: on, body: mb, documentElement: D.documentElement, fonts: D.fonts, defaultView: window};
      M.run.call(window, doc, on); setSt('ok');
      const t0 = new URLSearchParams(location.search).get('t'), b0 = t0 && root.querySelector(`button[data-t="${CSS.escape(t0)}"]`);
      if (b0) requestAnimationFrame(() => { b0.click(); b0.scrollIntoView({block: 'center'}); });
      /* 고른 회사의 페이지로 가는 길 */
      const go = () => {
        root.querySelectorAll('.golink').forEach(x => x.remove());
        const me = mb.classList.contains('sel') && root.querySelector('.me[data-t]'), say = root.querySelector('.mm>.say') || root.querySelector('.say'), t = me && tickOf(me.dataset.t);
        if (t && say) { const a = D.createElement('a'); a.className = 'golink'; a.href = coHref(t); a.textContent = '회사 페이지 보기'; say.append(a); }
      };
      root.addEventListener('click', () => requestAnimationFrame(go)); D.addEventListener('keydown', () => requestAnimationFrame(go));
    };
    document.head.append(s);
  }, [k, name]);
  return (
    <main className="mapv">
      <p className="mback"><a href="?s=map">산업 지도 모두 보기</a>{deals > 0 && <a href={`?s=map&i=${k}&v=deal`}>출처가 있는 거래 {deals}건</a>}</p>
      {st === 'fail' && <p className="empty">지도를 불러오지 못했어요. 새로고침해 보세요.</p>}
      <div ref={box} aria-busy={st === 'load'} />
    </main>
  );
}
