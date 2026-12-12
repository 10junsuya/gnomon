// 날짜 고르기만 Astryx 부품 (노몬 테마, 한국어). 대화창을 열 때만 내려받는다.
import {Theme} from '@astryxdesign/core/theme';
import {InternationalizationProvider} from '@astryxdesign/core/i18n';
import '@astryxdesign/core/astryx.css';
import {DateInput} from '@astryxdesign/core/DateInput';
import {nomonTheme} from './astryxTheme';
const fmt = v => v.replaceAll('-', '. ') + '.';
export default function ProDate({label, value, onChange, max}) {
  return (
    <Theme theme={nomonTheme}><InternationalizationProvider locale="ko-KR">
      <DateInput label={label} value={value} onChange={onChange} max={max} format={fmt} placeholder="날짜 고르기" presentation="popover" />
    </InternationalizationProvider></Theme>
  );
}
