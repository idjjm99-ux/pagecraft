"""PageCraft v12.53.0 — 길잡이 안내 주황: 열기 단추·안내 줄·가야 할 탭
기준: v12.52.0 Lite.
 1) 길잡이(설정 칸 안내) 색 파랑 → 주황: 안내 줄·[열기]/[펼치기] 단추·가야 할 탭/접힌 칸 테두리.
    파랑은 '지금 고른 것'(선택 개체 탭)에만 남김. 단추 #C2410C = 흰 글씨 대비 5.2(AA)
Usage: python3 -I patch/patch_v12530.py <PageCraft_v12.52.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.52.0 · 장식선 색·빈 곳 붙여넣기·Esc 저장'" in html, 'needs v12.52.0'
assert 'pc-v12530' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12530*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.
R("#inspector details > summary.pc-cue,#inspectorTabs .pc-cue{box-shadow:inset 3px 0 0 #2563eb,0 0 0 2px rgba(37,99,235,.28)!important;background:linear-gradient(90deg,rgba(37,99,235,.10),rgba(37,99,235,0) 70%)!important;border-radius:8px;animation:pcCueGlow 1.6s ease-in-out 2}",
  "#inspector details > summary.pc-cue,#inspectorTabs .pc-cue{box-shadow:inset 0 0 0 2px #F97316,0 0 0 3px rgba(249,115,22,.22)!important;background:#FFF7ED!important;border-radius:8px;animation:pcCueGlow 1.6s ease-in-out 2}/*pc-v12530 길잡이 주황*/")
R("@keyframes pcCueGlow{50%{box-shadow:inset 3px 0 0 #2563eb,0 0 0 5px rgba(37,99,235,.18)}",
  "@keyframes pcCueGlow{50%{box-shadow:inset 0 0 0 2px #F97316,0 0 0 6px rgba(249,115,22,.16)}")
R(".pc-cue-bar{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;margin:6px 10px 2px;padding:7px 8px 7px 11px;border:1px solid #BFDBFE;border-radius:9px;background:#EFF6FF;color:#1E3A8A;",
  ".pc-cue-bar{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;margin:6px 10px 2px;padding:7px 8px 7px 11px;border:1px solid #FDBA74;border-radius:9px;background:#FFF7ED;color:#7C2D12;")
R(".pc-cue-bar button{flex:none;border:0;border-radius:7px;padding:5px 10px;background:#1D4ED8;color:#fff;",
  ".pc-cue-bar button{flex:none;border:0;border-radius:7px;padding:5px 10px;background:#C2410C;color:#fff;")
R(".pc-cue-bar button:hover{background:#1E40AF}", ".pc-cue-bar button:hover{background:#9A3412}")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.52.0 · 장식선 색·빈 곳 붙여넣기·Esc 저장';", "const BUILD_VERSION='PageCraft v12.53.0 · 길잡이 안내 주황: 열기 단추·안내 줄·가야 할 탭';")
R('Jungmin Jo · PageCraft v12.52.0</span>', 'Jungmin Jo · PageCraft v12.53.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
