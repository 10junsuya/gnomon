// Pro 화면만 따로 묶은 파일(pro.js)의 입구. main.jsx 가 ?s=pro&p=co 일 때만 불러온다
import {createRoot} from 'react-dom/client';
import ProCo from './ProCo';
import ProInd from './ProInd';
createRoot(document.getElementById('root')).render(<div className="app">{new URLSearchParams(location.search).get('p') === 'ind' ? <ProInd /> : <ProCo />}</div>);
