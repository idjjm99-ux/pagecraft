"""PageCraft v12.71.0 — 흐름도 되돌리기 뒤 선택 유지
기준: v12.70.0 Lite.
 1) 흐름도 하나를 고른 채 되돌리기(Ctrl+Z)·다시 실행(Ctrl+Y) → 고른 흐름도·단계 그대로
    원인: undo()가 개체 종류와 상관없이 st.selected를 모두 비움
    - 되돌린 뒤 같은 페이지에 그 흐름도가 없거나 숨김·보관이면 예전처럼 선택 풀림
    - 고른 단계가 사라졌으면 단계 선택만 풀고 흐름도 선택은 유지
    - 글상자·표 등 다른 개체, 여러 개 선택은 예전 그대로. 저장 데이터 변화 없음
 2) 앱 안 설명서(PC_MANUAL) 8장에 한 줄
 3) 위 도구줄 2줄 고침: 1351~1499 폭에서 단추·칸 좌우 여백만 줄임(글씨·기능 그대로, 다른 폭은 안 건드림)
    v12.70 [글상자] 단추로 1366 폭 여유 0px · 1440 폭 15px 넘침 → 글꼴에 따라 2줄이 되던 것
Usage: python3 -I patch/patch_v12710.py <PageCraft_v12.70.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.70.0 · 사용법 메뉴·앱 안 설명서·글상자 단추·빈 페이지 시작 안내·임시저장 바로 복구·새 문서 양식'" in html, 'needs v12.70.0'
assert 'pc-v12710' not in html, 'already patched'

# ── 1) 되돌리기·다시 실행 뒤 흐름도 선택 유지 ──
R(""" if(!previous)return;++mediaDocumentGeneration;mediaImportTokens.clear();st.project=previous;st.selected.clear();saveLocal();""",
  """ if(!previous)return;
 /*pc-v12710 흐름도 하나만 골랐으면 되돌린 뒤에도 그대로. 단계가 사라졌으면 단계 선택만 풂(안 풀면 Delete·방향키가 막힘)*/
 const keepFlow=st.selected.size===1&&obj()?.kind==='flow'?firstId():null;
 ++mediaDocumentGeneration;mediaImportTokens.clear();st.project=previous;st.selected.clear();
 const flowObj=keepFlow&&obj(keepFlow);
 if(flowObj?.kind==='flow'&&!flowObj.hidden&&!flowObj.unplaced){st.selected.add(keepFlow);if(st.flowNode&&!flowObj.flow?.nodes?.some(n=>n.id===st.flowNode.nodeId))st.flowNode=null;}
 saveLocal();""")

# ── 2) 앱 안 설명서 8장 ──
R("""<kbd>Delete</kbd> 칸 삭제, <kbd>Esc</kbd> 고르기 해제입니다.</li>""",
  """<kbd>Delete</kbd> 칸 삭제, <kbd>Esc</kbd> 고르기 해제입니다.<br><kbd>Ctrl+Z</kbd>·<kbd>Ctrl+Y</kbd> 뒤에도 고른 흐름도와 칸이 그대로 유지됩니다.</li>""")

# ── 3) 위 도구줄 1줄 유지(1351~1499 폭) ──
R("#app .ribbon .eraser-size-control{font-size:0;gap:0}}",
  "#app .ribbon .eraser-size-control{font-size:0;gap:0}}\n@media(min-width:1351px) and (max-width:1499px){#app .ribbon{column-gap:6px;padding-left:10px;padding-right:10px}#app .ribbon .ribbon-group{padding-right:6px}#app .ribbon .tool-btn{min-width:50px;padding-left:6px;padding-right:6px}}")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.70.0 · 사용법 메뉴·앱 안 설명서·글상자 단추·빈 페이지 시작 안내·임시저장 바로 복구·새 문서 양식';", "const BUILD_VERSION='PageCraft v12.71.0 · 흐름도 되돌리기 뒤 선택 유지';")
R('Jungmin Jo · PageCraft v12.70.0</span>', 'Jungmin Jo · PageCraft v12.71.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
