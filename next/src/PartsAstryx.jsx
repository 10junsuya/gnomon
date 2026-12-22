// 부품 비교판의 Astryx 칸 (노몬 테마 입힘)
import {useState} from 'react';
import {Theme} from '@astryxdesign/core/theme';
import {InternationalizationProvider} from '@astryxdesign/core/i18n';
import '@astryxdesign/core/astryx.css';
import {Button} from '@astryxdesign/core/Button';
import {TabList, Tab} from '@astryxdesign/core/TabList';
import {Table, useTableSortable, useTableSortableState} from '@astryxdesign/core/Table';
import {Typeahead, createStaticSource} from '@astryxdesign/core/Typeahead';
import {Tooltip} from '@astryxdesign/core/Tooltip';
import {DropdownMenu} from '@astryxdesign/core/DropdownMenu';
import {Banner} from '@astryxdesign/core/Banner';
import {DateInput} from '@astryxdesign/core/DateInput';
import {Drawer, DrawerHeader} from '@astryxdesign/core/Drawer';
import {HStack} from '@astryxdesign/core/Layout';
import {nomonTheme} from './astryxTheme';

const Wrap = ({children}) => <Theme theme={nomonTheme}><InternationalizationProvider locale="ko-KR">{children}</InternationalizationProvider></Theme>;

function ATable({rows, cols}) {
  const data = rows.map(r => ({id: r[0], q: r[1], rev: r[2], opm: r[3], revN: parseFloat(String(r[2]).replace(/,/g, '')) || -1, opmN: parseFloat(r[3]) || -1}));
  const {sortedData, sortConfig} = useTableSortableState({data, defaultSort: [{sortKey: 'revN', direction: 'descending'}]});
  const sort = useTableSortable(sortConfig);
  const columns = [{key: 'id', header: cols[0]}, {key: 'q', header: cols[1]},
    {key: 'revN', header: cols[2], align: 'end', sortable: true, renderCell: r => r.rev},
    {key: 'opmN', header: cols[3], align: 'end', sortable: true, renderCell: r => r.opm}];
  return <Table data={sortedData} columns={columns} idKey="id" hasHover density="compact" plugins={{sort}} />;
}
function ASearch({items}) {
  const [v, setV] = useState(null);
  const [src] = useState(() => createStaticSource(items.map(([n, c]) => ({id: c + n, label: n, auxiliaryData: {code: c}})), {keywords: i => [i.auxiliaryData.code]}));
  return <Typeahead label="회사 찾기" searchSource={src} value={v} onChange={setV} placeholder="회사 이름이나 기호" />;
}
function ATabs({items}) { const [t, setT] = useState(items[0]); return <TabList value={t} onChange={setT}>{items.map(n => <Tab key={n} value={n} label={n} />)}</TabList>; }
function ADate({today}) { const [d, setD] = useState(today); return <DateInput label="자료 날짜" value={d} onChange={setD} max={today} presentation="popover" format={v => v.replaceAll('-', '. ') + '.'} />; }

function APanel({children}) { const [on, set] = useState(false); return <><Button label="숫자 옆 칸 열기" variant="secondary" onClick={() => set(true)} /><Drawer isOpen={on} onOpenChange={set} hasScrim={false} width={440} label="본업 이익률"><DrawerHeader title="본업 이익률" onOpenChange={set} /><div className="npin">{children}</div></Drawer></>; }

export default function PartsAstryx({part, data}) {
  return <Wrap>{{
    button: <HStack gap={2}><Button label="폴더 설정" variant="secondary" /><Button label="자료 담기" variant="primary" /><Button label="달력 열기" variant="secondary" size="sm" /></HStack>,
    tabs: <ATabs items={data.tabs} />,
    table: <ATable rows={data.rows} cols={data.cols} />,
    search: <ASearch items={data.items} />,
    tooltip: <Tooltip content="최근 4분기 영업이익을 매출로 나눈 값"><Button label="영업이익률" variant="secondary" /></Tooltip>,
    menu: <DropdownMenu button={{label: '내려받기', variant: 'secondary'}} items={[{label: '표를 CSV로', value: 'csv'}, {label: '표를 엑셀로', value: 'xlsx'}, {label: '출처 목록', value: 'src'}]} />,
    date: <ADate today={data.today} />,
    alert: <Banner status="info" title="실적 숫자를 2026-12-05에 받았어요" description="그 뒤에 나온 공시는 아직 반영되지 않았어요." />,
    panel: <APanel>{data.panel}</APanel>,
  }[part]}</Wrap>;
}
