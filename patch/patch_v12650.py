"""PageCraft v12.65.0 — 편집 막대 본문 가림 수정 · 작은 화면 좌우 패널 접기
기준: v12.64.0 Lite.
 1) 좌우 패널 접기: 편집 칸 위 막대 양 끝 단추(왼쪽 = 페이지 목록, 오른쪽 = 상세 설정). 접으면 그 열 0 → 편집 칸 넓어짐.
    고른 상태는 이 PC에 기억(localStorage 'pc-pane-fold', 문서 데이터 아님). 설정 칸을 여는 동작(openInspector·
    놓지 못한 개체·위 '연결' 등 설정 길잡이·사용법 길잡이 단계)은 접힌 칸을 자동으로 펼침
    ('배치 잠금'은 v12.38부터 작은 창이라 해당 없음 — 옛 inspector 경로에만 넣어 둠)
 2) 편집 막대가 편집 칸보다 넓을 때 두 줄(높이 약 2배)로 본문을 덮기 전에 먼저 군더더기(종류 이름·'글자 크기' 글씨·
    구분선) 숨겨 한 줄에 맞춤(pc-qb-tight). 그래도 넓으면 예전처럼 두 줄
 CSS: .workspace 열 너비를 변수(--pc-lw·--pc-rw, 기본값 = 예전 값)로 → 접힘 규칙 2줄을 그 옆에.
      단추 규칙은 .zoom-ui 옆, 한 줄 맞춤 규칙은 pc-qb-fit(두 줄) 옆. 덧칠 없음
Usage: python3 -I patch/patch_v12650.py <PageCraft_v12.64.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.64.0 · 끌어 여러 개 고르기·Ctrl+X/A/G·앞뒤 순서 키·그림 자동 줄이기·그룹 해제 단추 바로잡기'" in html, 'needs v12.64.0'
assert 'pc-v12650' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12650*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# 1-a) 작업 칸 격자: 좌우 열 너비를 변수로(기본값 = 예전 값 → 펼친 상태 계산 결과 그대로) + 접힘 규칙
R('.workspace{display:grid;grid-template-columns:232px minmax(480px,1fr) 305px;flex:1;min-height:0}',
  '.workspace{display:grid;grid-template-columns:var(--pc-lw,232px) minmax(480px,1fr) var(--pc-rw,305px);flex:1;min-height:0}\n'
  '.workspace.pc-fold-l{--pc-lw:0px}.workspace.pc-fold-r{--pc-rw:0px}\n'
  '.workspace.pc-fold-l>.left-pane,.workspace.pc-fold-r>.right-pane{visibility:hidden;overflow:hidden;border:0}')
R('@media(max-width:1350px){.workspace{grid-template-columns:198px minmax(420px,1fr) 270px}',
  '@media(max-width:1350px){.workspace{grid-template-columns:var(--pc-lw,198px) minmax(420px,1fr) var(--pc-rw,270px)}')
R(' .workspace{grid-template-columns:186px minmax(360px,1fr) 232px}',
  ' .workspace{grid-template-columns:var(--pc-lw,186px) minmax(360px,1fr) var(--pc-rw,232px)}')

# 1-b) 단추: 편집 칸 위 막대 왼쪽 끝(페이지 목록) · 확대 단추 오른쪽 끝(상세 설정)
ICO_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 4.5v15M6 8.5h1M6 11h1"/></svg>'
ICO_R = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M14.5 4.5v15M17 8.5h1M17 11h1"/></svg>'
R('<div class="stage-nav"><div><span class="dot"></span>',
  '<div class="stage-nav"><div><button type="button" class="pc-pane-tog" data-pc-fold="l" aria-expanded="true" title="페이지 목록 접기 — 편집 칸 넓게" aria-label="페이지 목록 접기">' + ICO_L + '</button><span class="dot"></span>')
R('<button data-action="zoomFit" title="화면 맞춤">맞춤</button></div></div>',
  '<button data-action="zoomFit" title="화면 맞춤">맞춤</button><button type="button" class="pc-pane-tog" data-pc-fold="r" aria-expanded="true" title="상세 설정 접기 — 편집 칸 넓게" aria-label="상세 설정 접기">' + ICO_R + '</button></div></div>')
R('.zoom-ui span{font-size:10px;color:#60788f;min-width:45px;text-align:center}',
  '.zoom-ui span{font-size:10px;color:#60788f;min-width:45px;text-align:center}\n'
  '.pc-pane-tog{display:inline-grid;place-items:center;flex:0 0 auto;width:30px;min-width:30px;height:28px;padding:0;border:1px solid #dce4ee;border-radius:7px;background:white;color:#385a79;cursor:pointer}\n'
  '.pc-pane-tog svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}\n'
  '.pc-pane-tog:hover{background:#eef4fb;border-color:#b9cfe6}\n'
  '.pc-pane-tog[aria-expanded="false"]{background:#e3eefb;border-color:#8fb5de;color:#1d5fa3}\n'
  '.zoom-ui .pc-pane-tog{margin-left:6px}')

# 1-c) 접기·펼치기·기억. 설정 칸을 여는 동작은 접힌 상세 설정을 펼침
R("window.pcQuickFitY=pcQuickFitY;window.pcQuickClampY=pcQuickClampY;\n",
  "window.pcQuickFitY=pcQuickFitY;window.pcQuickClampY=pcQuickClampY;\n"
  "/*pc-v12650 좌우 패널 접기: 편집 칸 넓게. 고른 상태는 이 PC에 기억(문서 데이터 아님)*/\n"
  "function pcPaneFold(side,fold,quiet){const ws=document.querySelector('.workspace');if(!ws)return;const cls='pc-fold-'+side;fold=!!fold;if(ws.classList.contains(cls)===fold)return;ws.classList.toggle(cls,fold);\n"
  " const b=document.querySelector(`.pc-pane-tog[data-pc-fold=\"${side}\"]`),name=side==='l'?'페이지 목록':'상세 설정';\n"
  " if(b){b.setAttribute('aria-expanded',String(!fold));b.title=fold?name+' 펼치기':name+' 접기 — 편집 칸 넓게';b.setAttribute('aria-label',fold?name+' 펼치기':name+' 접기');}\n"
  " if(quiet)return;try{localStorage.setItem('pc-pane-fold',(ws.classList.contains('pc-fold-l')?'l':'')+(ws.classList.contains('pc-fold-r')?'r':''));}catch(e){}\n"
  " window.dispatchEvent(new Event('resize'));}\n"
  "window.pcPaneShow=side=>pcPaneFold(side,false);\n"
  "document.addEventListener('click',e=>{const b=e.target.closest?.('.pc-pane-tog');if(!b)return;const s=b.dataset.pcFold;pcPaneFold(s,b.getAttribute('aria-expanded')!=='false');});\n"
  "{let v='';try{v=localStorage.getItem('pc-pane-fold')||'';}catch(e){}if(v.includes('l'))pcPaneFold('l',true,true);if(v.includes('r'))pcPaneFold('r',true,true);}\n")
R("function openInspector(tab,accordion){\n if(st.inspectorTab!==tab)",
  "function openInspector(tab,accordion){window.pcPaneShow?.('r');\n if(st.inspectorTab!==tab)")
R("function showUnplacedPanel(){\n st.inspectorTab='page';",
  "function showUnplacedPanel(){window.pcPaneShow?.('r');\n st.inspectorTab='page';")
R("case 'pageLockMenu':{st.inspectorTab='page';",
  "case 'pageLockMenu':{window.pcPaneShow?.('r');st.inspectorTab='page';")
R("requestAnimationFrame(()=>{\n   st.inspectorTab=cfg[0];",
  "requestAnimationFrame(()=>{window.pcPaneShow?.('r');\n   st.inspectorTab=cfg[0];")
R("guideMode='tour';guideStep=i;const s=GUIDE_STEPS[i],last=i===GUIDE_STEPS.length-1;pcGuideDemo(s);",
  "guideMode='tour';guideStep=i;const s=GUIDE_STEPS[i],last=i===GUIDE_STEPS.length-1;window.pcPaneShow?.('l');window.pcPaneShow?.('r');pcGuideDemo(s);") # 길잡이 단계만('볼까요?' 질문은 안 펼침)

# 2) 편집 막대: 두 줄로 늘이기 전에 군더더기 숨겨 한 줄에(pc-qb-tight)
R("if(had)bar.classList.remove('pc-qb-fit','rv-qb-wrap');\n const h0=bar.offsetHeight;if(bar.getBoundingClientRect().width>avail){",
  "if(had)bar.classList.remove('pc-qb-fit','rv-qb-wrap');bar.classList.remove('pc-qb-tight');\n"
  " const h0=bar.offsetHeight;if(bar.getBoundingClientRect().width>avail)bar.classList.add('pc-qb-tight');/*pc-v12650 두 줄(본문 덮음) 전에 한 줄 맞춤*/if(bar.getBoundingClientRect().width>avail){")
R("#quickBar.pc-qb-fit .quick-payload{flex-wrap:wrap;row-gap:4px;flex:1 1 0;min-width:0}",
  "#quickBar.pc-qb-fit .quick-payload{flex-wrap:wrap;row-gap:4px;flex:1 1 0;min-width:0}\n"
  "/* 그 전에 한 줄 맞춤: 종류 이름·'글자 크기' 글씨(칸 풍선말에 있음)·구분선 숨김 */\n"
  "#quickBar.pc-qb-tight .quick-kind,#quickBar.pc-qb-tight .quick-payload>.sep{display:none}\n"
  "#quickBar.pc-qb-tight .quick-size-wrap{font-size:0;gap:0;margin-right:0}\n"
  "#quickBar.pc-qb-tight .quick-drag-handle{padding:0 5px}")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.64.0 · 끌어 여러 개 고르기·Ctrl+X/A/G·앞뒤 순서 키·그림 자동 줄이기·그룹 해제 단추 바로잡기';", "const BUILD_VERSION='PageCraft v12.65.0 · 편집 막대 본문 가림 수정 · 작은 화면 좌우 패널 접기';")
R('Jungmin Jo · PageCraft v12.64.0</span>', 'Jungmin Jo · PageCraft v12.65.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
