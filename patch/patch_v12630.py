"""PageCraft v12.63.0 — 정리: 겹친 CSS 규칙·덧씌운 함수 합침(동작 그대로)
기준: v12.62.0 Lite.
 동작은 그대로, 코드만 정리.
 1) JS 덧씌운 함수 3개 → 함수 하나로 합침(원 정의 제거, 나중 정의를 정식 선언으로)
    - textSwatch: 옛 선언(글자색만) 지움, 고른 글자/전체 색 판단하는 판을 선언으로
    - pcTcWhole: 원본 → pcTcWholeBox(글상자 전체 색), 편집 이어가기 판을 pcTcWhole 선언으로(pcTcWhole38 없앰)
    - pcTablePaste: 옛 선언(서식 없는 붙여넣기) 지움, 서식 같이 붙이는 판을 선언으로
    세 함수 모두 같은 범위(rv-app-v11 IIFE 최상위), 값으로 붙잡은 곳 없음(호출만) → 실행 결과 같음
 2) pc-ui-css: 뒤 규칙(같은 묶음·같은 선택자·같은 속성, 우선 같거나 높음)에 늘 덮이는 선언 37개 지움.
    비게 된 규칙 8개·빈 @media 1개도 지움(대부분 발표 도구줄 쪽 겹친 덧칠)
 3) pc-ui-css 21번째 줄(22KB 한 줄) → 규칙마다 줄바꿈(공백만 바뀜, assert로 확인)
Usage: python3 -I patch/patch_v12630.py <PageCraft_v12.62.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.62.0 · 색 → 그라데이션 순서 고침'" in html, 'needs v12.62.0'
assert 'pc-v12630' not in html, 'already patched'

# ── 1) JS 덧씌운 함수 합침 ──────────────────────────────
# textSwatch: 옛 선언 지우고, 나중 덮어쓴 판을 선언으로
R("function textSwatch(color){if(!obj()||!['text','shape'].includes(obj().kind))return;formatText('color',color);}\n", '')
R("textSwatch=function(color){const o=obj();if(!o||!['text','shape'].includes(o.kind)||!color)return;pcTcApply(color,pcTcRange(o));};",
  "function textSwatch(color){const o=obj();if(!o||!['text','shape'].includes(o.kind)||!color)return;pcTcApply(color,pcTcRange(o));}")
# pcTcWhole: 원본 = 글상자 전체 색(pcTcWholeBox), 감싼 판 = pcTcWhole 선언
assert 'pcTcWholeBox' not in html
R("function pcTcWhole(color){const o=obj();if(!o||!['text','shape'].includes(o.kind))return;\n if(st.editing&&st.editing.id===o.id)finishEditing(true);",
  "function pcTcWholeBox(color){const o=obj();if(!o||!['text','shape'].includes(o.kind))return;\n if(st.editing&&st.editing.id===o.id)finishEditing(true);")
R("const pcTcWhole38=pcTcWhole;\npcTcWhole=function(color){const o=obj();const node=pcTcEditNode(o);",
  "// 편집 중이면 색 바꾼 뒤 같은 자리에서 계속 입력\nfunction pcTcWhole(color){const o=obj();const node=pcTcEditNode(o);")
R("pcTcWhole38(color)", "pcTcWholeBox(color)", 2)
R("계속 입력할 수 있습니다':'글씨색을 바꿨습니다 · 계속 입력할 수 있습니다');};", "계속 입력할 수 있습니다':'글씨색을 바꿨습니다 · 계속 입력할 수 있습니다');}")
# pcTablePaste: 옛 선언(서식 없음) 지우고, 서식 같이 붙이는 판을 선언으로
seg, _ = cut("function pcTablePaste(raw){", "+(addR||addC?` (행 ${addR}개·열 ${addC}개 자동 추가 · Ctrl+Z로 되돌리기)`:' · Ctrl+Z로 되돌리기'));return true;}\n")
assert 'pcClipFormats' not in seg and 1700 < len(seg) < 1900, len(seg)
R("pcTablePaste=function(raw){", "/*pc-v12630*/function pcTablePaste(raw){")
R("+' · Ctrl+Z로 되돌리기');return true;};", "+' · Ctrl+Z로 되돌리기');return true;}")
for k in ('textSwatch', 'pcTcWhole', 'pcTablePaste'):
    assert html.count(f'function {k}(') == 1 and f'{k}=function' not in html, k
assert 'pcTcWhole38' not in html

# ── 2) pc-ui-css: 늘 덮이는 선언 지움 (old, new) — new가 ''면 규칙째 지움 ──
CSS_DEAD = [
 ('.brand small{font-size:9px;font-weight:700;letter-spacing:.12em;color:#7990a7}',
  '.brand small{font-size:9px;font-weight:700;letter-spacing:.12em}'),
 ('.save-status{color:#8b9aa8;font-size:10px;white-space:nowrap;margin:0 6px}',
  '.save-status{font-size:10px;white-space:nowrap;margin:0 6px}'),
 ('.muted-text{font-size:10px;color:#8797a7}',
  '.muted-text{font-size:10px}'),
 ('.inspector-tip{font-size:10px;color:#97a7b7;line-height:1.55;padding:0 4px}',
  '.inspector-tip{line-height:1.55;padding:0 4px}'),
 ('.quick-bar .quick-kind{font-size:10px;color:#7290a8;padding:0 8px}',
  '.quick-bar .quick-kind{font-size:10px;padding:0 8px}'),
 ('.text-swatch{height:20px;width:20px;min-width:20px;border:1px solid #9caabb;border-radius:5px;padding:0!important;display:grid;place-items:center;font-weight:800;font-size:10px;box-shadow:0 1px 2px #0002;transition:transform .14s,box-shadow .14s}',
  '.text-swatch{height:20px;width:20px;min-width:20px;border-radius:5px;padding:0!important;display:grid;place-items:center;font-weight:800;font-size:10px;transition:transform .14s,box-shadow .14s}'),
 ('.placement-choices .shape-preview.pentagon{clip-path:polygon(50% 0,100% 35%,82% 100%,18% 100%,0 35%);border-radius:0;}\n',
  ''),
 ('.placement-choices .shape-preview.hexagon{clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%);border-radius:0;}\n',
  ''),
 ('.rv-layer-name{flex:1;display:flex;align-items:center;gap:5px;min-width:0;text-align:left;font-size:10px;}',
  '.rv-layer-name{flex:1;gap:5px;min-width:0;text-align:left;font-size:10px;}'),
 ('#stageHost .rv-table [data-cell-editable].rv-cell-active{outline:2px solid #3987be;outline-offset:-3px;}\n',
  ''),
 ('#stageHost .rv-data-table [data-cell-editable].rv-cell-active{outline:3px solid #17699D;outline-offset:-3px;}\n',
  ''),
 ('#presentation #rvPresentToolbarToggle{border-radius:7px;\n font-size:11px;\n border:1px solid var(--rv-present-rule,#c6d8e7);color:var(--rv-present-ink,#254462);\n}\n',
  ''),
 ('#presentation .presentation-actions [data-action="prevSlide"],\n#presentation .presentation-actions [data-action="nextSlide"]{\n box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;\n width:128px!important;min-width:128px!important;max-width:128px;\n height:37px!important;min-height:37px!important;max-height:37px;\n padding:0 8px!important;margin:0;border-radius:6px!important;\n border:1px solid var(--rv-present-accent,#9c8661)!important;\n background:var(--rv-present-bg,#24313d)!important;color:var(--rv-present-ink,#e8ddca)!important;\n font:600 12px/1.15 "Gowun Batang","NanumMyeongjo",Georgia,serif;\n text-align:center;white-space:nowrap;vertical-align:middle;\n box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--rv-present-accent,#88795e) 18%,transparent)!important;\n}',
  '#presentation .presentation-actions [data-action="prevSlide"],\n#presentation .presentation-actions [data-action="nextSlide"]{\n box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;\n width:128px!important;\n height:37px!important;min-height:37px!important;max-height:37px;\n margin:0;border-radius:6px!important;\n border:1px solid var(--rv-present-accent,#9c8661)!important;\n background:var(--rv-present-bg,#24313d)!important;color:var(--rv-present-ink,#e8ddca)!important;\n font:600 12px/1.15 "Gowun Batang","NanumMyeongjo",Georgia,serif;\n text-align:center;white-space:nowrap;vertical-align:middle;\n box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--rv-present-accent,#88795e) 18%,transparent)!important;\n}'),
 ('#presentation.rv-toolbar-collapsed .presentation-heading,#presentation.rv-toolbar-collapsed .presentation-actions{display:none}\n',
  ''),
 ('/* v0.9.14: coherent live toolbar icons and a smooth expanded-to-corner dock. */\n\n#presentation .presentation-heading,#presentation .presentation-actions{\n  opacity:1;visibility:visible;\n  transition:opacity .23s ease .18s,visibility .23s ease .18s;\n}',
  '/* v0.9.14: coherent live toolbar icons and a smooth expanded-to-corner dock. */\n\n#presentation .presentation-heading,#presentation .presentation-actions{\n  opacity:1;visibility:visible;\n}'),
 ('#presentation #rvPresentToolbarToggle{\n  width:94px;height:33px;min-height:33px;justify-content:center;\n  padding:0 5px!important;white-space:nowrap;\n}',
  '#presentation #rvPresentToolbarToggle{white-space:nowrap;\n}'),
 ('@media(prefers-reduced-motion:reduce){#presentation .presentation-top,#presentation .presentation-actions,#presentation .presentation-heading{transition:none}}\n',
  ''),
 ('#presentation .presentation-top button:focus-visible{\n outline:2px solid #F0DCAB!important;outline-offset:2px;\n}\n',
  ''),
 ('#quickBar .quick-lock,#quickBar [data-action="locked"]{outline:1px solid #a0d4b1!important;background:#e8f8ef!important;color:#19613c!important;min-width:58px!important}',
  '#quickBar .quick-lock,#quickBar [data-action="locked"]{outline:1px solid #a0d4b1!important;background:#e8f8ef!important;color:#19613c!important}'),
 ('#rv-app-signature{font-size:10px;color:#8D9BA8;white-space:nowrap;margin-left:auto;align-self:center;flex-shrink:0}',
  '#rv-app-signature{font-size:10px;white-space:nowrap;margin-left:auto;align-self:center;flex-shrink:0}'),
]
css0 = html.index('<style id="pc-ui-css">'); css1 = html.index('</style>', css0)
for old, new in CSS_DEAD:
    i = html.index(old); assert css0 < i < css1, old[:60]
    R(old, new)

# ── 3) pc-ui-css 21번째 줄(22KB 한 줄) → 규칙마다 줄바꿈 ──
def split_top(seg):
    """최상위 '}' 뒤에 줄바꿈(따옴표·괄호·주석 안은 건드리지 않음). 공백 말고는 바뀌지 않음."""
    out=[];d=0;q=None;p=0;i=0;n=len(seg)
    while i<n:
        c=seg[i]
        if q:
            if c=='\\':i+=1
            elif c==q:q=None
        elif seg.startswith('/*',i): i=seg.index('*/',i)+2; continue
        elif c in '"\'':q=c
        elif c=='{':d+=1
        elif c=='}':
            d-=1
            if d==0: out.append(seg[p:i+1]);p=i+1
        i+=1
    out.append(seg[p:])
    return '\n'.join(x for x in out if x)
i = html.index(':root{--ui:#f5f7fb;'); j = html.index('\n', i); seg = html[i:j]
assert j - i > 20000 and html.count(seg) == 1
new = split_top(seg); assert new.replace('\n', '') == seg and new.count('\n') > 150
R(seg, new)


# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.62.0 · 색 → 그라데이션 순서 고침';", "const BUILD_VERSION='PageCraft v12.63.0 · 정리: 겹친 CSS 규칙·덧씌운 함수 합침(동작 그대로)';")
R('Jungmin Jo · PageCraft v12.62.0</span>', 'Jungmin Jo · PageCraft v12.63.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
