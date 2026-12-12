import {useEffect, useRef} from 'react';

// Hairline 그림(입체 선 그림)을 화면에 올린다. 엔진(kernel.js)은 lucasmarkes/hairline 의 것 그대로 (MIT).
let kernel;
const loadKernel = () => kernel || (kernel = new Promise((ok, no) => {
  const s = document.createElement('script'); s.src = '/hl/kernel.js'; s.onload = ok; s.onerror = no; document.head.append(s);
}));
const figures = {};
const loadFigure = name => figures[name] || (figures[name] = loadKernel().then(() => new Promise((ok, no) => {
  window.hairline = fig => ok(fig);
  const s = document.createElement('script'); s.type = 'module'; s.src = `/hl/${name}.js`; s.onerror = no; document.head.append(s);
})));

export default function Hairline({name, label}) {
  const ref = useRef(null);
  useEffect(() => {
    let handle, dead = false;
    loadFigure(name).then(fig => {
      if (dead || !ref.current) return;
      const HL = window.HL, stage = ref.current;
      HL.inject(document);
      stage.setAttribute('data-hairline', fig.name);
      const svg = HL.mk('svg', {viewBox: '0 0 400 320', 'aria-hidden': 'true'}, stage);
      handle = fig.mount({stage, svg, read: {textContent: ''}}, fig.range[1]);
    });
    return () => { dead = true; if (handle) handle.destroy(); };
  }, [name]);
  return <div className="hl" ref={ref} role="img" aria-label={label} />;
}
