"""PageCraft v12.74.0 — 발표 숫자 이어 누르면 두 자리 쪽으로 바로
기준: v12.73.0 Lite.
 1) 발표 숫자키: Enter 없이 이어 누르면 두 자리(1 0 → 10쪽). 발표 화면·발표자 보기 창 공통
    - 뒤에 숫자가 더 올 수 있을 때만 0.6초 기다림(10쪽 이상 문서의 1, 20쪽 이상 문서의 1·2 …). 그 밖은 바로. Enter = 안 기다림
    - 카드 있는 쪽: 한 자리 = 그 번호 카드(예전 그대로), 두 자리 = 그 쪽
    - 번호로 바로 넘어간 뒤 1초 안의 Enter 한 번은 삼킴(예전 '12 Enter' 습관대로 눌러도 13쪽으로 안 넘어감)
    - 기다리는 동안 다른 길로 넘어가거나 발표를 끝내면 번호는 지움
 2) [이동] 메뉴 글·앱 안 설명서·단축키 표
Usage: python3 -I patch/patch_v12740.py <PageCraft_v12.73.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
def cut(a, b):
    """a로 시작해 b로 끝나는 유일한 구간을 잘라 돌려줌(제거)"""
    global html
    assert html.count(a) == 1, ('start', a[:60]); i = html.index(a)
    j = html.index(b, i) + len(b); seg = html[i:j]; html = html[:i] + html[j:]; return seg, i
assert "BUILD_VERSION='PageCraft v12.73.0 · 발표 이동 방식 고르기 · 켬·끔 토글 스위치'" in html, 'needs v12.73.0'
assert 'pc-v12740' not in html, 'already patched'

# ── 1) 숫자 이어 누르기 ──────────────────────────────────
R("const PC_GO={buf:'',timer:0,", "const PC_GO={buf:'',ate:0,timer:0,")
R("""  if(!PC_GO.buf&&(k==='0'||pcPresentHasCards())){pcGotoClear();k==='0'?navigateHome():navigateBox(Number(k));return true;}
  if(PC_GO.buf.length<3)PC_GO.buf+=k;pcGotoMsg(doc,PC_GO.buf+'쪽으로 이동 · Enter');return true;}
 if(k==='Enter'&&PC_GO.buf){e.preventDefault();const n=Number(PC_GO.buf),P=st.project.pages;pcGotoClear();
  if(n>=1&&n<=P.length)slideTo(P[n-1].id);else pcGotoMsg(doc,n+'쪽은 없습니다 · 1~'+P.length+'쪽',1800);return true;}
""", """  if(!PC_GO.buf&&k==='0'){pcGotoClear();navigateHome();return true;}
  PC_GO.buf+=k;const go=()=>{pcGotoGo(doc);PC_GO.ate=performance.now();};
  if(Number(PC_GO.buf)*10>st.project.pages.length){go();return true;} // 뒤에 숫자가 더 와도 그런 쪽이 없음 → 바로
  pcGotoMsg(doc,PC_GO.buf+(pcGotoCard()?'번 카드로 이동':'쪽으로 이동'));clearTimeout(PC_GO.timer);PC_GO.timer=setTimeout(go,600);return true;}
 if(k==='Enter'&&(PC_GO.buf||ate)){e.preventDefault();if(PC_GO.buf)pcGotoGo(doc);return true;}
""")
R("function pcPresentKey(e){ /*발표 화면·발표자 보기 창 공통. 처리했으면 true*/\n", """/*pc-v12740 번호로 넘어가기: 카드 있는 쪽의 한 자리 = 카드, 그 밖 = 그 쪽*/
function pcGotoCard(){return PC_GO.buf.length===1&&pcPresentHasCards();}
function pcGotoGo(doc){
 const n=Number(PC_GO.buf),card=pcGotoCard(),P=st.project.pages;pcGotoClear();
 if(card){if(!navigateBox(n))pcGotoMsg(doc,n+'번 카드는 없습니다',1800);}
 else if(n<=P.length)slideTo(P[n-1].id);else pcGotoMsg(doc,n+'쪽은 없습니다 · 1~'+P.length+'쪽',1800);
}
function pcPresentKey(e){ /*발표 화면·발표자 보기 창 공통. 처리했으면 true*/
 const ate=PC_GO.ate&&performance.now()-PC_GO.ate<1000;PC_GO.ate=0; // 번호로 막 넘어온 직후의 Enter 한 번은 번호에 딸린 것
""")
# 기다리는 동안 다른 길(카드 클릭·앞뒤 단추 등)로 넘어가거나 발표를 끝내면 번호를 지움
R("function slideTo(id,history=true,routeTransition=null){if(", "function slideTo(id,history=true,routeTransition=null){if(PC_GO.buf)pcGotoClear();if(")
R("function closePresentation(){pcPresenterClose();", "function closePresentation(){pcGotoClear();pcPresenterClose();")

# ── 2) 글 ────────────────────────────────────────────────
R("←·→ 같은 장 안에서 이동<br>숫자키 = 그 번호 카드", "←·→ 같은 장 안에서 이동<br>1~9 = 카드 · 10부터 = 그 쪽")
R("←·→ 1쪽부터 끝까지 이동<br>번호 + Enter = 그 쪽", "←·→ 1쪽부터 끝까지 이동<br>숫자 = 그 쪽 (1 0 → 10쪽)")
R("<td>숫자 번호를 치고 <kbd>Enter</kbd> (예: <code>1 2 Enter</code> → 12쪽)</td>", "<td>번호를 이어 누름 (예: <kbd>1</kbd> <kbd>0</kbd> → 10쪽)</td>")
R("   <li>목차형 문서는 발표 도구줄 <b>[이동: 자동 ▾]</b>", """   <li>10쪽 이상인 문서에서 <kbd>1</kbd>만 누르면, 뒤에 숫자가 더 오는지 0.6초 기다린 뒤 이동합니다.<br><kbd>Enter</kbd>를 누르면 기다리지 않고 바로 이동합니다.</li>
   <li>카드가 있는 쪽에서 한 자리 숫자는 그 번호 카드, 두 자리 숫자는 그 쪽으로 이동합니다.</li>
   <li>목차형 문서는 발표 도구줄 <b>[이동: 자동 ▾]</b>""")
R("같은 장 안에서만 이동하고, 숫자키는 카드로 이동합니다.", "같은 장 안에서만 이동하고, 숫자키 1~9는 카드로 이동합니다.")
R("로 1쪽부터 끝까지, 번호 + <kbd>Enter</kbd>로 원하는 쪽에 갑니다.", "로 1쪽부터 끝까지, 숫자키는 늘 그 쪽으로 이동합니다.")
R("{keys:'1~9 · 번호+Enter',when:'발표',does:'카드 있는 쪽: 그 번호 카드로 / 카드 없는 쪽과 [이동: 순서대로]: 번호를 치고 Enter → 그 쪽으로'", "{keys:'1~9 · 이어 누르기(1 0 → 10쪽) · 번호+Enter',when:'발표',does:'카드 있는 쪽: 1~9 그 번호 카드 · 10부터 그 쪽 / 카드 없는 쪽과 [이동: 순서대로]: 그 쪽으로 · Enter를 누르면 기다리지 않고 바로'")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.73.0 · 발표 이동 방식 고르기 · 켬·끔 토글 스위치';", "const BUILD_VERSION='PageCraft v12.74.0 · 발표 숫자 이어 누르면 두 자리 쪽으로 바로';")
R('Jungmin Jo · PageCraft v12.73.0</span>', 'Jungmin Jo · PageCraft v12.74.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
