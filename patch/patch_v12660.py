"""PageCraft v12.66.0 — 지움 복원 단추 고정·배경 그라데이션 단추·그래프 고르기 그림·Enter 줄바꿈 바로잡기·표 칸 줄바꿈·붙여넣기 설명·타임라인 이음선·간편바 정리
기준: v12.65.0 Lite.
 1) (할 일 적기)
Usage: python3 -I patch/patch_v12660.py <PageCraft_v12.65.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.65.0 · 편집 막대 본문 가림 수정 · 작은 화면 좌우 패널 접기'" in html, 'needs v12.65.0'
assert 'pc-v12660' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12660*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.65.0 · 편집 막대 본문 가림 수정 · 작은 화면 좌우 패널 접기';", "const BUILD_VERSION='PageCraft v12.66.0 · 지움 복원 단추 고정·배경 그라데이션 단추·그래프 고르기 그림·Enter 줄바꿈 바로잡기·표 칸 줄바꿈·붙여넣기 설명·타임라인 이음선·간편바 정리';")
R('Jungmin Jo · PageCraft v12.65.0</span>', 'Jungmin Jo · PageCraft v12.66.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
