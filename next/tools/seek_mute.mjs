// node tools/seek_mute.mjs [문장 파일] : 조용히 버리는 말 찾기. 문장에서 낱말을 하나씩 빼 보고, 빼도 읽은 것(조건, 못 읽은 말, 안 쓴 말)이 똑같으면 그 말은 말없이 버려진 것
import {parse} from '../src/proseek.js'; import fs from 'fs';
const here = new URL('.', import.meta.url).pathname, rd = f => { const s = fs.readFileSync(`${here}../public/${f}`, 'utf8'); return JSON.parse(s.slice(s.indexOf('{'), s.lastIndexOf('}') + 1)); }, X = {P: rd('prokr.js'), F: rd('find.js'), W: rd('findw.js')};
const E = JSON.parse(fs.readFileSync(`${here}seek_exam.json`, 'utf8')), L = process.argv[2] ? fs.readFileSync(process.argv[2], 'utf8').split('\n').filter(Boolean) : Object.values(E).flat().map(z => z[1]), k = q => { const r = parse(q, X); return JSON.stringify([r.c, r.lost.join(' '), r.note]); }, n = {};
// 뜻이 없거나 다른 말과 겹쳐 버려도 되는 말
const OK = /^(회사|기업|곳|데|업체|상장사|종목|중|중에|중에서|가운데|관련|공시|공시를|공시가|공시한|한|하는|있는|만드는|파는|찾아줘|보여줘|알려줘|그리고|이고|또|및|둘|다|모두|최근|올해|1년|전보다|작년보다|1년간|지금|현재|발행한|발행하고|낸|난|나온|된|되는|의|약|좀|더|이상|넘게|넘는|업종|주식|기준|동안|안에|사이|사이에|새)[은는이가을를도만]?$/;
L.forEach(q => { const w = q.split(' '), a = k(q); if (w.length < 2) return; w.forEach((x, i) => { if (!OK.test(x) && k(w.filter((_, j) => j !== i).join(' ')) === a) (n[x] ||= []).push(q); }); });
const A = Object.entries(n).sort((a, b) => b[1].length - a[1].length); console.log('문장', L.length, '말없이 버려진 말', A.length); A.forEach(([x, q]) => console.log(x, q.length, '|', q[0]));
