import {StrictMode} from 'react';
import {createRoot} from 'react-dom/client';
import '@fontsource/familjen-grotesk/500.css';
import '@fontsource/familjen-grotesk/600.css';
import '@fontsource/ibm-plex-sans-kr/400.css';
import '@fontsource/ibm-plex-sans-kr/500.css';
import '@fontsource/ibm-plex-sans-kr/600.css';
import './app.css';
import App from './App.jsx';

const q = new URLSearchParams(location.search);
if (q.get('s') === 'pro' && ['co', 'ind'].includes(q.get('p'))) {   // Pro 는 무거워서 열 때만 받는다
  const s = document.createElement('script');
  s.src = './pro.js'; s.onerror = () => { document.getElementById('root').textContent = 'Desk 화면을 불러오지 못했어요. 새로 고침해 주세요.'; };
  document.head.append(s);
} else createRoot(document.getElementById('root')).render(<StrictMode><App /></StrictMode>);
