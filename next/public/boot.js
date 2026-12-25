// 처음 받는 것 고르기: Desk(?s=pro&p=co, ind)는 pro.js 만, 나머지 화면은 본 앱 묶음만. 예전에는 Desk 를 열 때도 본 앱 묶음 3.3MB 를 같이 받았다
// 파일을 두 번 눌러 열어도 되게 보통 스크립트로 둔다. 본 앱 묶음의 이름은 묶을 때 vite.config.js 가 data-main 에 적는다
(function (me) {
  var q = new URLSearchParams(location.search), p = q.get('p'), desk = q.get('s') === 'pro' && (p === 'co' || p === 'ind'), add = function (tag, o) { var e = document.createElement(tag); for (var k in o) e[k] = o[k]; document.head.append(e); return e; };
  if (desk) add('link', {rel: 'preload', as: 'script', href: './prokr.js'});   // 가장 큰 자료를 화면 코드와 나란히 받는다
  add('script', {src: desk ? './pro.js' : me.dataset.main}).onerror = function () { document.getElementById('root').textContent = (desk ? 'Desk 화면' : '화면') + '을 불러오지 못했어요. 새로 고침해 주세요.'; };
})(document.currentScript);
