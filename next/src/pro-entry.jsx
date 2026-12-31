// Pro 화면만 따로 묶은 파일(pro.js)의 입구. public/boot.js 가 ?s=pro&p=co, ind 일 때만 불러온다
// 본 앱 묶음 없이 혼자 열리므로 글꼴과 바탕 모양(app.css)을 여기서도 부른다. 차례는 main.jsx 와 같게
document.title = 'GNOMON Desk';
import '@fontsource/familjen-grotesk/500.css';
import '@fontsource/familjen-grotesk/600.css';
import '@fontsource/ibm-plex-sans-kr/400.css';
import '@fontsource/ibm-plex-sans-kr/500.css';
import '@fontsource/ibm-plex-sans-kr/600.css';
import './app.css';
import {createRoot} from 'react-dom/client';
import Safe from './Safe';
import ProCo from './ProCo';
import ProInd from './ProInd';
import ProIndShip from './ProIndShip';
import ProTerm from './ProTerm';
const q = new URLSearchParams(location.search);   // i=ship 은 조선 시안. 고르는 자리에는 아직 없다
createRoot(document.getElementById('root')).render(<div className="app"><Safe>{q.get('p') !== 'ind' ? <ProCo /> : q.get('i') === 'ship' ? <ProIndShip /> : <ProInd />}</Safe><ProTerm /></div>);
