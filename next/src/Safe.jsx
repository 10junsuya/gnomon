// 화면 하나가 멈춰도 앱 전체가 하얘지지 않게 감싼다. 메뉴로 다른 화면에 갈 수 있고, 다시 열 수 있다
import {Component} from 'react';
const GO = [['오늘', '?s=pro&p=co&v=day'], ['회사 찾기', '?s=pro&p=co&v=find'], ['비교', '?s=pro&p=co&v=vs'], ['산업', '?s=pro&p=ind']];
export default class Safe extends Component {
  state = {e: null};
  static getDerivedStateFromError(e) { return {e}; }
  render() {
    if (!this.state.e) return this.props.children;
    return <div className="term safe" role="alert"><header className="safe-top"><b>GNOMON <i>Desk</i></b><nav aria-label="화면">{GO.map(([n, u]) => <a key={u} href={u}>{n}</a>)}</nav></header>
      <main><h1>이 화면을 여는 중에 멈췄어요</h1><p>저장해 둔 관심 기업과 넣은 숫자는 그대로 있어요.</p><button type="button" onClick={() => location.reload()}>다시 열기</button></main></div>;
  }
}
