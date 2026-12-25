"""거래 상대 이름이 같은 회사인지 견줄 열쇠. 'The Boeing Company'와 'Boeing', '테슬라(Tesla, Inc.)'와 'Tesla'를 하나로 본다.
Holdings, Group, 나라 이름이 붙은 것은 다른 법인일 수 있어 합치지 않는다."""
import re
END = r'(?:company|co|corporation|corp|incorporated|inc|limited|ltd|llc|plc|gmbh|ag|sa|spa|nv|bv|ab|as|oy|kk|lp|pte|pty|sas|srl)'
KO = {'보잉': 'boeing', '에어버스': 'airbus', '테슬라': 'tesla', '애플': 'apple', '아마존': 'amazon', '구글': 'google', '인텔': 'intel', '퀄컴': 'qualcomm', '마이크론': 'micron', '소니': 'sony', '화이자': 'pfizer', '노바티스': 'novartis', '머크': 'merck', '지멘스': 'siemens', '폭스바겐': 'volkswagen', '포드': 'ford', '제너럴모터스': 'gm', 'generalmotors': 'gm', '스텔란티스': 'stellantis', '리비안': 'rivian', '베스타스': 'vestas', '도요타': 'toyota', '록히드마틴': 'lockheedmartin', '쉘': 'shell', '엑손모빌': 'exxonmobil', '아스트라제네카': 'astrazeneca', '사노피': 'sanofi', '로슈': 'roche', '일라이릴리': 'elililly'}
def one(s):
    s = re.sub(r'\(주\)|㈜|주식회사|\(유\)|유한회사|\(재\)|\(사\)', ' ', s); s = re.sub(r'[.,&\'"’/\-_]', ' ', s.lower()); w = s.split()
    if len(w) > 1 and w[0] == 'the': w = w[1:]
    while len(w) > 1 and (re.fullmatch(END, w[-1]) or len(w[-1]) == 1 and w[-1].isascii()): w = w[:-1]
    k = re.sub(r'[^0-9a-z가-힣]', '', ''.join(w)); return KO.get(k, k)
def keys(n):
    n = re.sub(r'\(주\)|㈜|주식회사', ' ', n); out = []; m = re.fullmatch(r'\s*(.+?)\s*\(([^()]+(?:\([^()]*\))?[^()]*)\)\s*', n)
    for s in ([m[1], m[2]] if m else [n]):
        k = one(s)
        if len(k) >= 3 or re.fullmatch(r'[가-힣]{2}', k) or k in ('gm', 'kt', 'lg', 'sk'): out.append(k)
    return out[:1] if m and (re.search(r'미국|중국|일본|베트남|한국|지사|공장|본사|국내|해외|법인|구\b|舊|사업|국$', m[2]) or len(out) > 1 and len(out[1]) < 4) else out
