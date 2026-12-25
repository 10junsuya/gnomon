// 엑셀 내보내기(src/proxlout.js): 묶음을 다시 풀어 칸과 숫자를 견준다. node tools/test_xlout.mjs
import {xlsxBytes, trim} from '../src/proxlout.js'; import zlib from 'zlib';
const rows = [['항목', '26.3Q'], ['이익률 & <몫>', 14.98847040737894], ['매출', 13579.24999], ['글', '=1+1'], ['정수', 12], ['없음', null], ['깨진 값', NaN]], b = Buffer.from(xlsxBytes(rows, '재무/표')), F = {}; let p = 0, bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('틀림', m); } };
while (b.readUInt32LE(p) === 0x04034b50) { const n = b.readUInt32LE(p + 18), l = b.readUInt16LE(p + 26), d = b.subarray(p + 30 + l, p + 30 + l + n); F[b.subarray(p + 30, p + 30 + l)] = d.toString(); if (zlib.crc32) ok(zlib.crc32(d) === b.readUInt32LE(p + 14), '검사합'); p += 30 + l + n; }
const s = F['xl/worksheets/sheet1.xml']; ok(s.includes('<v>14.99</v>') && s.includes('<v>13579.2</v>') && s.includes('<v>12</v>'), '숫자 자리'); ok(s.includes('이익률 &amp; &lt;몫&gt;'), '기호'); ok(!/NaN|null|8847/.test(s), '깨진 값'); ok(/t="inlineStr"><is><t xml:space="preserve">=1\+1/.test(s), '셈식은 글로'); ok(F['xl/workbook.xml'].includes('name="재무 표"'), '시트 이름'); ok(trim(-1e-9) === 0, '아주 작은 값');
console.log(bad ? `엑셀 내보내기 틀림 ${bad}` : '엑셀 내보내기 맞음'); process.exitCode = bad ? 1 : 0;
