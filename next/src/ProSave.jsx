// Pro '자료 담기' 대화창: 틀·고르기 상자·버튼은 직접 만들고, 날짜 고르기만 Astryx
import {useState, useRef, useEffect, lazy, Suspense} from 'react';
const ProDate = lazy(() => import('./ProDate'));

export default function ProSave({onClose, companies, today}) {
  const ref = useRef(null);
  const [date, setDate] = useState(today);
  useEffect(() => { ref.current?.showModal(); }, []);
  return (
    <dialog className="dlg" ref={ref} onClose={onClose} aria-labelledby="dlg-t">
      <form method="dialog">
        <h2 id="dlg-t">자료 담기</h2>
        <label>회사<select className="field" name="co" defaultValue={companies[0]}>{companies.map(c => <option key={c}>{c}</option>)}</select></label>
        <label>자료 종류<select className="field" name="kind">{['공시', '실적 발표', '보도', '내 메모'].map(c => <option key={c}>{c}</option>)}</select></label>
        <div className="dlg-date"><Suspense fallback={<label>자료 날짜<input className="field" type="date" defaultValue={today} max={today} /></label>}>
          <ProDate label="자료 날짜" value={date} onChange={setDate} max={today} /></Suspense></div>
        <label>메모 (선택)<input className="field" name="memo" autoComplete="off" /></label>
        <div className="acts"><button className="btn" value="cancel">취소</button><button className="btn pri" value="save">자료함에 담기</button></div>
      </form>
    </dialog>
  );
}
