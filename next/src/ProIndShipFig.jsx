// LNG운반선을 옆에서 자른 가는 선 그림. 고른 자리만 파랗다. 비율은 17만 4천㎥급 멤브레인형의 길이와 높이를 따른다
const TX = {ins: [430, 22, 430, 92, '화물창 보냉재'], hse: [150, 22, 150, 62, '선실'], ele: [232, 22, 196, 78, '전기·계측·제어'], pip: [606, 22, 606, 104, '배관 스풀'], dck: [790, 22, 790, 106, '갑판기계·크레인'], blk: [700, 262, 700, 208, '선체 블록·형강'], eng: [96, 262, 118, 192, '주기관'], prt: [190, 262, 140, 186, '엔진 부품'], gen: [292, 262, 190, 170, '발전기관'], fir: [410, 262, 206, 190, '소화·환경설비']};
const TANK = [[236, 344], [360, 476], [492, 608], [624, 716]];
export default function ShipFig({on, pick}) {
  const G = ({k, children}) => <g className={'shg' + (on === k ? ' on' : '')} onClick={() => pick(k)}>{children}</g>;
  return <svg className="shsv" viewBox="0 0 880 280" role="img" aria-label="LNG운반선 단면에서 기자재가 놓이는 자리">
    <G k="blk"><path className="s0" d="M44 118H800L842 108C838 128 832 146 826 160C840 166 850 176 850 188C850 200 838 208 818 208H112C92 208 84 198 78 186L60 160Z" /><path d="M224 200H806M224 118V208M352 122V200M484 122V200M616 122V200M728 118V208M760 118V208" className="lo" />{[250, 276, 302, 328, 380, 406, 432, 458, 512, 538, 564, 590, 642, 668, 694].map(x => <path key={x} className="lo" d={`M${x} 200V208`} />)}</G>
    <path className="wl" d="M4 166H60M828 166H876" />
    <g className="nb"><path d="M60 160C50 162 46 170 46 178M34 158V204H50V158Z" /><path d="M58 172C52 160 66 160 62 176C66 194 52 194 58 180ZM60 176H84" /></g>
    <G k="ins">{TANK.map(([a, b]) => <g key={a}><path className="s1" d={`M${a} 134L${a + 14} 100H${b - 14}L${b} 134V182L${b - 12} 194H${a + 12}L${a} 182Z`} /><path className="s0" d={`M${a + 6} 136L${a + 18} 106H${b - 18}L${b - 6} 136V179L${b - 15} 188H${a + 15}L${a + 6} 179Z`} /></g>)}</G>
    <G k="hse"><path className="s0" d="M124 118V66H188V118Z" /><path className="s0" d="M116 66V56H196V66Z" /><path className="lo" d="M124 79H188M124 92H188M124 105H188" />{[132, 144, 156, 168, 180].map(x => <path key={x} className="lo" d={`M${x} 58.5V63.5`} />)}<path className="s0" d="M84 118V76L92 70H110V118Z" /><path d="M92 70V62M102 70V60M156 56V40M150 46H162" /></G>
    <G k="eng"><path className="s0" d="M96 200V170H100V150H140V170H146V200Z" /><path className="lo" d="M96 184H146" /></G>
    <G k="prt">{[106, 115, 124, 133].map(x => <path key={x} className="s1" d={`M${x - 3} 150V143H${x + 3}V150ZM${x} 170V184`} />)}</G>
    <G k="gen"><path className="s0" d="M158 176V160H182V176ZM182 173V163H194V173Z" /><path className="s0" d="M158 152V136H182V152ZM182 149V139H194V149Z" /></G>
    <G k="fir"><path className="s0" d="M160 202V188H170V202ZM174 202V188H184V202ZM198 202V182H212V202Z" /></G>
    <G k="ele"><path className="s0" d="M200 118V88H214V118Z" /><path className="lo" d="M207 88V118M203 96H204.5M210 96H211.5" /></G>
    <G k="pip"><path d="M224 113H730M224 109H730M224 105H232M544 109V96H560V109M552 96V90M544 99H560" />{[290, 418, 550, 670].map(x => <path key={x} className="s0" d={`M${x - 7} 109V100H${x + 7}V109Z`} />)}</G>
    <G k="dck"><path className="s0" d="M742 118V106H756V118ZM772 116C772 108 786 108 786 116V117H772Z" /><path d="M796 117V110H806V116M812 113L826 118V130M520 109V74L556 66M520 80L540 70M822 128H830" /></G>
    {Object.entries(TX).map(([k, [x, y, tx, ty, n]]) => <g key={k} className={'sht0' + (on === k ? ' on' : '')} onClick={() => pick(k)} role="button" tabIndex={0} aria-pressed={on === k} onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(k); } }}><path d={`M${x} ${y > 100 ? y - 15 : y + 6}L${tx} ${ty}`} /><text x={x} y={y} textAnchor="middle">{n}</text></g>)}
  </svg>;
}
