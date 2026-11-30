"""PageCraft v12.55.0 — 단추 겹침 정리
기준: v12.54.0 Lite.
 1) 간편편집바 자리: 위 한계가 고정 65·70px(머리줄 높이)라 개체가 무대 위쪽이면 바가 도구줄·확대 단추를 덮음
    → 무대 칸(#stageViewport) 안으로: 개체 위 자리 없으면 개체 아래, 둘 다 없으면(무대 칸 < 바) 예전 자리. 여러 개 고름·손으로 옮긴 자리·끌기도 같은 한계
Usage: python3 -I patch/patch_v12550.py <PageCraft_v12.54.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.54.0 · 안내 한 곳으로'" in html, 'needs v12.54.0'
assert 'pc-v12550' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12550*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# ── 1) 간편편집바 자리 = 무대 칸 안 ──
# 공통 계산(rv-app-v11 안): 위 한계 = 무대 칸 위+5, 아래 한계 = 창 아래−6(바닥 줄엔 단추 없음)
#   pcQuickY: 개체 위 → 개체 아래 → 둘 다 없으면(무대 칸이 바보다 작음, 1093×491 두 줄 바) 예전 자리(개체 위, 머리줄 아래)
#     = 고른 개체·회전 손잡이 대신 도구줄을 덮음(바 안에 같은 서식 단추 있음). data-pc-cramped 표시 → 측정에서 '불가피'로 따로 셈 / pcQuickClampY: 손으로 옮긴 자리 / pcQuickFitY: 두 줄로 늘어났을 때 다시 계산
R("function updateQuickBar(){",
  "/*pc-v12550 간편편집바 자리: 도구줄·확대 단추를 덮지 않게 무대 칸 안*/\n"
  "function pcQuickLo(){const v=document.getElementById('stageViewport');return v&&v.offsetParent?v.getBoundingClientRect().top+5:65;}\n"
  "function pcQuickCramp(on){const b=document.getElementById('quickBar');if(b){if(on)b.dataset.pcCramped='1';else delete b.dataset.pcCramped;}}\n"
  "function pcQuickY(top,bottom,h){const lo=pcQuickLo(),hi=Math.max(lo,innerHeight-h-6),up=top-h-11;if(up>=lo){pcQuickCramp(0);return up;}const down=bottom+11;if(down<=hi){pcQuickCramp(0);return down;}"
  "pcQuickCramp(1);return Math.max(65,up);}\n"
  "function pcQuickClampY(y,h){pcQuickCramp(0);const lo=pcQuickLo();return M.clamp(y,lo,Math.max(lo,innerHeight-h-8));}\n"
  "function pcQuickFitY(T,h){if(st.quickManual)return pcQuickClampY(T,h);const rs=[...st.selected].map(id=>$(`#stageHost .rv-object[data-object-id=\"${CSS.escape(id)}\"]`)?.getBoundingClientRect()).filter(Boolean);"
  "return rs.length?pcQuickY(Math.min(...rs.map(r=>r.top)),Math.max(...rs.map(r=>r.bottom)),h):pcQuickClampY(T,h);}\nwindow.pcQuickFitY=pcQuickFitY;window.pcQuickClampY=pcQuickClampY;\n"
  "function updateQuickBar(){")
# 여러 개 고름
R("topEdge=Math.min(...rects.map(r=>r.top)),", "topEdge=Math.min(...rects.map(r=>r.top)),bottomEdge=Math.max(...rects.map(r=>r.bottom)),")
R("bar.style.top=Math.round(M.clamp(st.quickManual.y,65,innerHeight-bar.offsetHeight-8))+'px';}",
  "bar.style.top=Math.round(pcQuickClampY(st.quickManual.y,bar.offsetHeight))+'px';}")
R("else{bar.style.left=Math.round(M.clamp(leftEdge,min,max))+'px';bar.style.top=Math.round(Math.max(65,topEdge-bar.offsetHeight-11))+'px';}",
  "else{bar.style.left=Math.round(M.clamp(leftEdge,min,max))+'px';bar.style.top=Math.round(pcQuickY(topEdge,bottomEdge,bar.offsetHeight))+'px';}")
# 하나 고름
R("const r=target.getBoundingClientRect();const top=Math.max(70,r.top-bar.offsetHeight-11),",
  "const r=target.getBoundingClientRect();const top=pcQuickY(r.top,r.bottom,bar.offsetHeight),")
R("bar.style.top=Math.round(M.clamp(st.quickManual.y,65,window.innerHeight-bar.offsetHeight-8))+'px';}",
  "bar.style.top=Math.round(pcQuickClampY(st.quickManual.y,bar.offsetHeight))+'px';}")
# 끌어 옮기기(installQuickBarGestures는 앞 스크립트 → window.pcQuickClampY)
R("y=M.clamp(e.clientY-d.dy,65,Math.max(65,innerHeight-bar.offsetHeight-8));\n    st.quickManual={id:d.id,x,y};",
  "y=window.pcQuickClampY?pcQuickClampY(e.clientY-d.dy,bar.offsetHeight):M.clamp(e.clientY-d.dy,65,Math.max(65,innerHeight-bar.offsetHeight-8));/*pc-v12550*/\n    st.quickManual={id:d.id,x,y};")
# 고른 개체 피하기 훅(9)은 그대로(65): 무대 칸 안 자리는 pcQuickY가 개체를 안 가림 → 이 훅은 무대 칸이 작을 때만 움직임(예전 동작)
# 폭 맞춤 훅(두 줄로 늘어남): 늘어난 만큼 위로(도구줄 덮음) → 늘어난 높이로 자리 다시 계산
R("const dh=bar.offsetHeight-h0,T=parseFloat(bar.style.top);if(dh>0&&Number.isFinite(T))bar.style.top=Math.round(Math.max(65,T-dh))+'px';} /* 두 줄로 늘어난 만큼 위로: 고른 개체 안 가림 */",
  "const dh=bar.offsetHeight-h0,T=parseFloat(bar.style.top);if(dh>0&&Number.isFinite(T))bar.style.top=Math.round(window.pcQuickFitY?pcQuickFitY(T-dh,bar.offsetHeight):Math.max(65,T-dh))+'px';} /* 두 줄로 늘어남: 그 높이로 자리 다시(개체 안 가림·도구줄 안 덮음, pc-v12550) */")

# 회전 손잡이 피하기(v12.48 훅)를 이름 붙여 두 줄 맞춤 뒤에도 다시 부름: 맞춤 훅이 바를 옮긴 뒤 손잡이를 덮던 것(1093×491)
R("EXT.on('afterQuickBar',()=>{const bar=$('#quickBar'),hd=$('#stageHost .pc-rot-handle');if(!bar||bar.hidden||!hd||st.drag)return;",
  "function pcRotAvoid(){const bar=$('#quickBar'),hd=$('#stageHost .pc-rot-handle');if(!bar||bar.hidden||!hd||st.drag)return;")
R("hd.classList.toggle('pc-rot-below');if(hit(bar.getBoundingClientRect(),hd.getBoundingClientRect()))hd.classList.toggle('pc-rot-below');});",
  "hd.classList.toggle('pc-rot-below');if(hit(bar.getBoundingClientRect(),hd.getBoundingClientRect()))hd.classList.toggle('pc-rot-below');}\nwindow.pcRotAvoid=pcRotAvoid;EXT.on('afterQuickBar',pcRotAvoid);/*pc-v12550*/")
R("bar.style.top=Math.round(window.pcQuickFitY?pcQuickFitY(T-dh,bar.offsetHeight):Math.max(65,T-dh))+'px';}",
  "{bar.style.top=Math.round(window.pcQuickFitY?pcQuickFitY(T-dh,bar.offsetHeight):Math.max(65,T-dh))+'px';window.pcRotAvoid?.();}}")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.54.0 · 안내 한 곳으로';", "const BUILD_VERSION='PageCraft v12.55.0 · 단추 겹침 정리';")
R('Jungmin Jo · PageCraft v12.54.0</span>', 'Jungmin Jo · PageCraft v12.55.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
