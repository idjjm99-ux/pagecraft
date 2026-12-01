"""PageCraft v12.59.0 — 사용법 그림 글자 박스 밖 삐져나옴 고침
기준: v12.58.0 Lite.
 원인: v12.58 위 줄(실제 단추 복사) 규칙 `.pc-ga .pga-rw`·`.pc-ga .pga-row`가 장면 안 같은 이름 요소까지 덮음
       → position:relative로 바뀌어 left/top이 '흐름 위치 + 밀기'가 됨 → 글자가 패널·목록 박스 밖으로
       영향 5장면: 표·그래프(칸·수치), 설정 찾기(목록·테두리), 테마(목록), 전환(목록), 저장(메뉴)
 고침: 위 줄 규칙을 `.pga-strip` 안으로 한정(위 줄 모양은 그대로, 장면 요소는 v12.57처럼 absolute)
Usage: python3 -I patch/patch_v12590.py <PageCraft_v12.58.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.58.0 · 사용법 실제 단추 · 위치 지도'" in html, 'needs v12.58.0'
assert 'pc-v12590' not in html, 'already patched'

# ── CSS: 사용법 그림 구역 — 위 줄 규칙을 .pga-strip 안으로 ──
R(".pc-ga .pga-row{position:relative;flex:none;display:flex;align-items:center;gap:4px;transform-origin:left center}",
  "/*pc-v12590 위 줄 규칙은 .pga-strip 안만(장면 목록 행·패널 행과 이름 같음). 간격 3px = v12.58 실제 보이던 값*/\n.pc-ga .pga-strip .pga-row{position:relative;flex:none;display:flex;align-items:center;gap:3px;transform-origin:left center}")
R(".pc-ga .pga-rw{position:relative;display:inline-flex;flex:none;border-radius:8px}",
  ".pc-ga .pga-strip .pga-rw{position:relative;display:inline-flex;flex:none;border-radius:8px}")
R('.pc-ga .pga-rw::after{content:"";', '.pc-ga .pga-strip .pga-rw::after{content:"";')
R(".pc-ga .pga-rw.hit::after{border-color:#F59E0B}", ".pc-ga .pga-strip .pga-rw.hit::after{border-color:#F59E0B}")
R(".pc-ga .pga-rw.foc::after,.pc-ga .pga-rw.hot::after{border-color:#F59E0B}",
  ".pc-ga .pga-strip .pga-rw.foc::after,.pc-ga .pga-strip .pga-rw.hot::after{border-color:#F59E0B}")

# ── 버전 문자열(BUILD_VERSION·하단 서명) ──
R("const BUILD_VERSION='PageCraft v12.58.0 · 사용법 실제 단추 · 위치 지도';", "const BUILD_VERSION='PageCraft v12.59.0 · 사용법 그림 글자 박스 안';")
R('Jungmin Jo · PageCraft v12.58.0</span>', 'Jungmin Jo · PageCraft v12.59.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
