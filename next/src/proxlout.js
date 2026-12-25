// 표를 진짜 엑셀 파일(.xlsx)로. 바깥 라이브러리 없이 시트 하나를 직접 쓴다. 시험: node tools/test_xlout.mjs
// 쓰는 법: saveXlsx(rows, '노몬-회사-재무.xlsx', '재무')   rows = [[머리...], [이름, 숫자나 글...], ...]. 숫자는 숫자 칸으로 들어가 엑셀에서 더하고 뺄 수 있다
const esc = s => String(s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\ufffe\uffff]/g, '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
/* 셈하다 생긴 꼬리(14.98847040737894)를 자른다: 100 넘으면 소수 한 자리, 1 넘으면 두 자리까지, 그보다 작으면 네 자리까지. 정수는 그대로 */
export const trim = v => { const a = Math.abs(v), d = a >= 100 ? 1 : a >= 1 ? 2 : 4; return +v.toFixed(d) || 0; };
const col = i => { let s = ''; for (i++; i; i = Math.floor((i - 1) / 26)) s = String.fromCharCode(65 + (i - 1) % 26) + s; return s; };
const wide = s => [...String(s)].reduce((n, c) => n + (c.charCodeAt(0) > 0x2e7f ? 2 : 1), 0);
/* 칸 하나. 빈 값은 쓰지 않는다. 꼴 번호: 1 머리, 2 정수, 3 소수 */
function cell(v, r, c, head) {
  if (v == null || v === '') return ''; const at = `${col(c)}${r + 1}`; if (typeof v === 'number') { if (!isFinite(v)) return ''; const z = trim(v); return `<c r="${at}" s="${head ? 1 : Number.isInteger(z) ? 2 : 3}"><v>${z}</v></c>`; }
  return `<c r="${at}" t="inlineStr"${head ? ' s="1"' : ''}><is><t xml:space="preserve">${esc(v).slice(0, 32000)}</t></is></c>`;
}
let TAB = null; const crc = b => { TAB ??= Uint32Array.from({length: 256}, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; }); let c = 0xffffffff; for (const x of b) c = TAB[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
/* 압축하지 않은 묶음(zip) */
function zip(files) {
  const te = new TextEncoder(), out = [], dir = []; let at = 0; for (const [name, text] of files) { const n = te.encode(name), b = te.encode(text), h = new DataView(new ArrayBuffer(30)), d = new DataView(new ArrayBuffer(46)), sum = crc(b);
    h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(12, 0x21, true); h.setUint32(14, sum, true); h.setUint32(18, b.length, true); h.setUint32(22, b.length, true); h.setUint16(26, n.length, true);
    d.setUint32(0, 0x02014b50, true); d.setUint16(4, 20, true); d.setUint16(6, 20, true); d.setUint16(14, 0x21, true); d.setUint32(16, sum, true); d.setUint32(20, b.length, true); d.setUint32(24, b.length, true); d.setUint16(28, n.length, true); d.setUint32(42, at, true);
    out.push(new Uint8Array(h.buffer), n, b); dir.push(new Uint8Array(d.buffer), n); at += 30 + n.length + b.length; }
  const size = dir.reduce((s, x) => s + x.length, 0), e = new DataView(new ArrayBuffer(22)); e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true); e.setUint32(12, size, true); e.setUint32(16, at, true); const all = [...out, ...dir, new Uint8Array(e.buffer)], z = new Uint8Array(all.reduce((s, x) => s + x.length, 0)); let p = 0; for (const x of all) { z.set(x, p); p += x.length; } return z;
}
const X = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n', NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', RL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', PK = 'http://schemas.openxmlformats.org/package/2006';
export function xlsxBytes(rows, sheet = '노몬') {
  const W = Math.max(1, ...rows.map(r => r.length)), w = Array.from({length: W}, (_, c) => Math.min(60, Math.max(9, ...rows.slice(0, 400).map(r => wide(typeof r[c] === 'number' ? trim(r[c]).toLocaleString('en-US') : r[c] ?? '') + 2)))), name = esc(sheet.replace(/[\\/?*[\]:]/g, ' ').slice(0, 31).trim() || '노몬');
  return zip([
    ['[Content_Types].xml', `${X}<Types xmlns="${PK}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>`],
    ['_rels/.rels', `${X}<Relationships xmlns="${PK}/relationships"><Relationship Id="rId1" Type="${RL}/officeDocument" Target="xl/workbook.xml"/></Relationships>`],
    ['xl/workbook.xml', `${X}<workbook xmlns="${NS}" xmlns:r="${RL}"><sheets><sheet name="${name}" sheetId="1" r:id="rId1"/></sheets></workbook>`],
    ['xl/_rels/workbook.xml.rels', `${X}<Relationships xmlns="${PK}/relationships"><Relationship Id="rId1" Type="${RL}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="${RL}/styles" Target="styles.xml"/></Relationships>`],
    ['xl/styles.xml', `${X}<styleSheet xmlns="${NS}"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.0###"/></numFmts><fonts count="2"><font><sz val="11"/><name val="맑은 고딕"/></font><font><b/><sz val="11"/><name val="맑은 고딕"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/><xf numFmtId="3" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`],
    ['xl/worksheets/sheet1.xml', `${X}<worksheet xmlns="${NS}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${w.map((n, i) => `<col min="${i + 1}" max="${i + 1}" width="${n}" customWidth="1"/>`).join('')}</cols><sheetData>${rows.map((r, i) => `<row r="${i + 1}">${r.map((v, c) => cell(v, i, c, i === 0)).join('')}</row>`).join('')}</sheetData></worksheet>`],
  ]);
}
export function saveXlsx(rows, file, sheet) { rows = rows.map(r => r.map(v => (typeof v === 'number' && Math.abs(v) >= 1e12 ? String(v) : v ?? ''))); const a = document.createElement('a'), u = URL.createObjectURL(new Blob([xlsxBytes(rows, sheet)], {type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'})); a.href = u; a.download = file.replace(/[\\/:*?"<>|]/g, ' ').replace(/(\.xlsx)?$/, '.xlsx'); a.click(); setTimeout(() => URL.revokeObjectURL(u), 4000); }
