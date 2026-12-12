// Pro '자료 담기' 대화창: Astryx 부품(대화창, 날짜 고르기, 고르기 상자, 글 상자)을 노몬 테마로
import {useState} from 'react';
import {Theme} from '@astryxdesign/core/theme';
import '@astryxdesign/core/astryx.css';
import {Dialog, DialogHeader} from '@astryxdesign/core/Dialog';
import {VStack, HStack} from '@astryxdesign/core/Layout';
import {DateInput} from '@astryxdesign/core/DateInput';
import {Selector} from '@astryxdesign/core/Selector';
import {TextInput} from '@astryxdesign/core/TextInput';
import {Button} from '@astryxdesign/core/Button';
import {nomonTheme} from './astryxTheme';

export default function ProSave({open, onClose, companies, today}) {
  const [co, setCo] = useState(companies[0]);
  const [kind, setKind] = useState('공시');
  const [date, setDate] = useState(today);
  const [memo, setMemo] = useState('');
  return (
    <Theme theme={nomonTheme}>
      <Dialog isOpen={open} onOpenChange={v => !v && onClose()} purpose="form" width={440} padding={4}>
        <VStack gap={4}>
          <DialogHeader title="자료 담기" />
          <Selector label="회사" options={companies} value={co} onChange={setCo} />
          <Selector label="자료 종류" options={['공시', '실적 발표', '보도', '내 메모']} value={kind} onChange={setKind} />
          <DateInput label="자료 날짜" value={date} onChange={setDate} max={today} />
          <TextInput label="메모" isOptional value={memo} onChange={setMemo} />
          <HStack gap={2} hAlign="end"><Button label="취소" variant="secondary" onClick={onClose} /><Button label="자료함에 담기" variant="primary" onClick={onClose} /></HStack>
        </VStack>
      </Dialog>
    </Theme>
  );
}
