"""PageCraft v12.67.0 — 표 칸 맞춤·표 높이 자동·발표 넘김 키·숫자 배지 숨김
기준: v12.66.0 Lite.
 1) 표 칸 글자 맞춤: 가로(왼쪽·가운데·오른쪽)·세로(위·가운데·아래). 상세 설정 표 칸 + 간편바 맞춤 단추·Ctrl+L/E/R도 고른 칸에
    (고른 칸 없으면 표 전체). 저장: cellStyles의 alignH·alignV, 기본값(가운데)이면 저장 안 함 → 옛 문서 그대로
 2) 표 높이 자동: 칸 내용이 늘면 다른 줄은 그대로 두고 표 개체 높이를 늘림(편집 중 바로). 아래 개체와 겹치거나
    페이지 아래로 넘치면 알림만. 같은 되돌리기 한 번에 함께 돌아감. 옛 문서는 열 때 모양 그대로(편집해서 늘 때만)
 3) 표 칸 한글 단어 단위 줄바꿈(keep-all). 예시·양식 표 4쪽 × 테마 38종 2,736칸 줄 수 차이 0 확인 후 적용
 4) 발표 넘기기(시중 발표 프로그램처럼):
    다음 = 클릭(빈 곳) · Space · Enter · → · PageDown · N · 휠 아래 / 이전 = ← · PageUp · Backspace · P · 휠 위
    처음·끝 = Home · End / 끝내기 = Esc. 목차 연결(위아래 단계)이 있는 문서만 ↑ = 위 단계 · ↓ = 첫 카드, 없으면 ↑↓도 이전·다음
    숫자: 연결 카드가 있는 쪽은 예전처럼 1~9 = 카드, 0 = 처음. 카드 없는 쪽은 번호 + Enter = 그 쪽(아래에 안내)
    발표 화면·발표자 보기 창이 같은 함수(pcPresentKey)
 5) 연결 개체 숫자 배지: 발표(청중) 화면엔 안 보임. 편집 화면은 그 개체를 고르거나 마우스를 올릴 때만 작게 + 풍선말
    "발표 중 숫자키 1 → ○○". 발표자 보기 창은 그대로 보임
Usage: python3 -I patch/patch_v12670.py <PageCraft_v12.66.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.66.0 · 메뉴 전환 흐름·지움 복원 고정·배경 그라데이션·그래프 그림 고르기·Enter 줄바꿈·간편바 정리'" in html, 'needs v12.66.0'
assert 'pc-v12670' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12670*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# ── 1) 표 칸 글자 맞춤 ─────────────────────────────────────────
# 저장 정리(validate): alignH·alignV는 기본값 아닐 때만 남김
R("""fontFamily:['Noto Sans KR','NanumSquare','Malgun Gothic','NanumMyeongjo'].includes(v.fontFamily)?v.fontFamily:null};
  }c.table.cellStyles=cleanStyles;""",
  """fontFamily:['Noto Sans KR','NanumSquare','Malgun Gothic','NanumMyeongjo'].includes(v.fontFamily)?v.fontFamily:null,...(v.alignH==='left'||v.alignH==='right'?{alignH:v.alignH}:{}),...(v.alignV==='top'||v.alignV==='bottom'?{alignV:v.alignV}:{})}; /*pc-v12670 칸 맞춤: 가운데면 저장 안 함*/
  }c.table.cellStyles=cleanStyles;""")
# 그리기: 칸 style에 맞춤
R("""if(style.fontFamily)cell.style.fontFamily=style.fontFamily;tr.append(cell);""",
  """if(style.fontFamily)cell.style.fontFamily=style.fontFamily;if(style.alignH)cell.style.textAlign=style.alignH;if(style.alignV)cell.style.verticalAlign=style.alignV;tr.append(cell);""")
# 상세 설정 표 칸: 글자 맞춤 줄
R("""<label title="표에서 고른 셀(여러 칸이면 범위)의 글자를 굵게">선택 셀 글자 굵게 <input type="checkbox" data-table-style="bold" ${style.bold?'checked':''}></label></div>""",
  """<label title="표에서 고른 셀(여러 칸이면 범위)의 글자를 굵게">선택 셀 글자 굵게 <input type="checkbox" data-table-style="bold" ${style.bold?'checked':''}></label></div>${pcCellAlignHTML(style,!!range)}""")
# 간편바: 글상자·도형 맞춤 단추 묶음을 함수 하나로(표에서도 같은 단추)
i = html.index('<span class="pc-qalign-group" role="group" aria-label="글자 맞춤">')
j = html.index('</svg></button></span>', i) + len('</svg></button></span>')
QALIGN = html[i:j]
assert QALIGN.count('data-action="textAlign') == 3 and html.count(QALIGN) == 1
R(QALIGN, "${pcQAlignHTML()}")
R("""controls.push('<button data-action="tableQuickBold" title="선택한 표 셀 글자 굵게">B</button>',""",
  """controls.push('<button data-action="tableQuickBold" title="선택한 표 셀 글자 굵게">B</button>',pcQAlignHTML('table'),""")
# 맞춤 동기·적용·Ctrl+L/E/R: 표(칸)도
R("""function pcAlignSync(){const L=pcAlignTargets(),v=L.length&&L.every(o=>(o.style.textAlign||'left')===(L[0].style.textAlign||'left'))?(L[0].style.textAlign||'left'):null;""",
  """function pcAlignSync(){const T=pcAlignTable(),L=pcAlignTargets(),v=T?pcCellAlignNow(T).h:L.length&&L.every(o=>(o.style.textAlign||'left')===(L[0].style.textAlign||'left'))?(L[0].style.textAlign||'left'):null;""")
R("""function pcSetTextAlign(v){if(!PC_ALIGN_NAME[v])return false;const list=pcAlignTargets();""",
  """function pcSetTextAlign(v){if(!PC_ALIGN_NAME[v])return false;if(pcAlignTable()){const ok=pcTableAlign('alignH',v);if(ok)status('표 칸 글자 '+PC_ALIGN_NAME[v]+' 맞춤 · Ctrl+Z로 되돌리기');return ok;}const list=pcAlignTargets();""")
R("""PC_ALIGN_KEYS[e.code]&&!e.target.closest?.('input,textarea,select')&&pcAlignTargets().length){""",
  """PC_ALIGN_KEYS[e.code]&&!e.target.closest?.('input,textarea,select')&&(pcAlignTargets().length||pcAlignTable())){""")
R("""{keys:'Ctrl+L / Ctrl+E / Ctrl+R',when:'글상자·도형 선택(글 편집 중 포함)',does:'글자 왼쪽 / 가운데 / 오른쪽 맞춤',where:'pcKeyEditor'},""",
  """{keys:'Ctrl+L / Ctrl+E / Ctrl+R',when:'글상자·도형·표 선택(글·칸 편집 중 포함)',does:'글자 왼쪽 / 가운데 / 오른쪽 맞춤 (표: 고른 칸, 없으면 표 전체)',where:'pcKeyEditor'},""")
R("""case 'pcPageGradient':""", """case 'pcTableAlign':{const b=event.target.closest('[data-action]');pcTableAlign(b.dataset.alignField,b.dataset.alignValue);}break;case 'pcPageGradient':""")
# CSS: 상세 설정 표 칸 맞춤 줄(표 칸 서식 구역)
R(""".rv-cell-format input[type=checkbox]{width:16px;height:16px;}""",
  """.rv-cell-format input[type=checkbox]{width:16px;height:16px;}
#inspector .pc-cell-align{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin:-2px 0 9px;padding:6px;border:1px solid #d7e2ed;border-radius:7px}
#inspector .pc-cell-align-name{font-size:11px;font-weight:600;color:#34465a;margin-right:auto;word-break:keep-all}
#inspector .pc-cell-align .pc-qalign-group button.pc-qalign{width:28px;min-width:28px;height:28px;min-height:28px;padding:0;border:0;border-radius:6px;background:transparent;color:#334155}
#inspector .pc-cell-align .pc-qalign-group button.pc-qalign:hover{background:#F3F6FA}
#inspector .pc-cell-align .pc-qalign-group button.pc-qalign[aria-pressed="true"]{background:#EAF1FE;color:#1D4ED8;box-shadow:inset 0 0 0 1px #BCD0F5}""")

# ── 3) 표 칸 한글 단어 단위 줄바꿈 ────────────────────────────────
R(""".rv-table .rv-data-table th,.rv-table .rv-data-table td{padding:5px 8px;white-space:pre-line;overflow-wrap:anywhere;line-height:1.15;""",
  """.rv-table .rv-data-table th,.rv-table .rv-data-table td{padding:5px 8px;white-space:pre-line;word-break:keep-all;overflow-wrap:anywhere;line-height:1.15;""")

# ── 2) 표 높이 자동: 칸 편집을 마치면(바뀐 때만) 높이 맞춤 ────────────────
R("""const o=obj(id);if(o&&value!==null&&o.table?.cells?.[row]?.[col]!==value)mutate(()=>{obj(id).table.cells[row][col]=value;});""",
  """const o=obj(id);if(o&&value!==null&&o.table?.cells?.[row]?.[col]!==value){mutate(()=>{obj(id).table.cells[row][col]=value;});window.pcTableGrow?.(id);} /*pc-v12670 내용이 늘면 표 높이도*/""")
R("""mutate(()=>{const cells=obj(o.id).table.cells;for(let i=0;i<rows.length;i++)for(let j=0;j<cols;j++)cells[range.r0+i][range.c0+j]=rows[i][j].slice(0,1000);});
 status(`${rows.length}행 × ${cols}열을 붙여넣었습니다.`);""",
  """mutate(()=>{const cells=obj(o.id).table.cells;for(let i=0;i<rows.length;i++)for(let j=0;j<cols;j++)cells[range.r0+i][range.c0+j]=rows[i][j].slice(0,1000);});
 status(`${rows.length}행 × ${cols}열을 붙여넣었습니다.`);pcTableGrow(o.id);""")
R("""+(addR||addC?` (행 ${addR}개·열 ${addC}개 자동 추가)`:'')+' · Ctrl+Z로 되돌리기');return true;}""",
  """+(addR||addC?` (행 ${addR}개·열 ${addC}개 자동 추가)`:'')+' · Ctrl+Z로 되돌리기');pcTableGrow(o.id);return true;}""")
R("""  const key=r+':'+c;t.cellStyles[key]||={};t.cellStyles[key][field]=field==='bold'?!!value:value;if(field==='fill')t.cellStyles[key].gradient=null;
 }});highlightTableSelection();
}""", """  const key=r+':'+c;t.cellStyles[key]||={};t.cellStyles[key][field]=field==='bold'?!!value:value;if(field==='fill')t.cellStyles[key].gradient=null;
 }});highlightTableSelection();
 if(field==='fontSize'||field==='bold'||field==='fontFamily')pcTableGrow(o.id); /*pc-v12670 글자가 커져도 표 높이*/
}""")

# ── 5) 숫자 배지: 발표 화면엔 안 그림, 편집 화면은 고르거나 올릴 때만 ─────────
R("""function navigationNumberLabels(stage,page){""", """function navigationNumberLabels(stage,page,where=''){""")
R("""  if(!numbered.length&&entry.anchor?.w>=80&&entry.anchor?.h>=50){
   const badge=document.createElement('span');badge.className='rv-navigation-number';badge.textContent=String(entry.number);badge.title='이동 단축키 '+entry.number;""",
  """  if(!numbered.length&&entry.anchor?.w>=80&&entry.anchor?.h>=50&&where!=='present'){ /*pc-v12670 청중 화면엔 숫자 배지 없음*/
   const badge=document.createElement('span');badge.className='rv-navigation-number';badge.textContent=String(entry.number);badge.title='이동 단축키 '+entry.number;
   badge.dataset.navTarget=entry.target;badge.dataset.tip='발표 중 숫자키 '+entry.number+' → '+(st.project.pages.find(q=>q.id===entry.target)?.title||'연결 페이지');
   if(where==='editor'&&pcNavBadgeOn(entry.target))badge.classList.add('pc-nav-on');""")
R("""navigationNumberLabels(slide,p);decorateCourtMainIcons(slide,p);host.append(slide);""",
  """navigationNumberLabels(slide,p,'present');decorateCourtMainIcons(slide,p);host.append(slide);""")
R("""navigationNumberLabels(host.firstElementChild,p);decorateCourtMainIcons(host.firstElementChild,p);""",
  """navigationNumberLabels(host.firstElementChild,p,'editor');decorateCourtMainIcons(host.firstElementChild,p);""")
R(""".rv-navigation-number{position:absolute;z-index:10010;pointer-events:none;font:800 13px/1.45 "Noto Sans KR",sans-serif;color:#fff;background:#253c59;border-radius:7px;padding:2px 8px;box-shadow:0 2px 9px #0002}""",
  """.rv-navigation-number{position:absolute;z-index:10010;pointer-events:none;font:800 13px/1.45 "Noto Sans KR",sans-serif;color:#fff;background:#253c59;border-radius:7px;padding:2px 8px;box-shadow:0 2px 9px #0002}
#stageHost .rv-navigation-number{font-size:11px;padding:1px 6px;border-radius:6px;opacity:0;translate:0 3px;transition:opacity .14s ease,translate .14s ease}
#stageHost .rv-navigation-number.pc-nav-on{opacity:1;translate:none}
#stageHost .rv-navigation-number::after{content:attr(data-tip);position:absolute;left:calc(100% + 6px);top:50%;translate:0 -50%;white-space:nowrap;word-break:keep-all;font:600 11px/1.45 "Noto Sans KR",sans-serif;color:#1E3A56;background:#fff;border:1px solid #C9D7E6;border-radius:6px;padding:1px 7px;box-shadow:0 2px 8px #0002}
@media(prefers-reduced-motion:reduce){#stageHost .rv-navigation-number{transition:none}}""")

# ── 4) 발표 넘기기 ─────────────────────────────────────────────
R("""  if(/^[0-9]$/.test(e.key)){e.preventDefault();if(!e.repeat)(e.key==='0'?navigateHome():navigateBox(Number(e.key)));return;}
  if(e.key==='ArrowRight'){e.preventDefault();navigateSibling(1);return;}
  if(e.key==='ArrowLeft'){e.preventDefault();navigateSibling(-1);return;}
  if(e.key==='ArrowUp'){e.preventDefault();navigateParent();return;}
  if(e.key==='ArrowDown'){e.preventDefault();navigateBox(1);return;}
  if(e.key==='Delete'||e.key==='Backspace')e.preventDefault();""",
  """  if(pcPresentKey(e))return; /*pc-v12670 넘김 키 한 곳*/
  if(e.key==='Delete')e.preventDefault();""")
R("""if(!$('#presentation').hidden){
  if(e.key==='Escape'){
""", """if(!$('#presentation').hidden){
  if(e.key==='Escape'){
   if(PC_GO.buf){e.preventDefault();pcGotoClear();return;} /*pc-v12670 번호 치던 중이면 번호만 지움*/
""")
R("""d.addEventListener('keydown',pcPresenterKeys);""", """d.addEventListener('keydown',pcPresenterKeys);d.addEventListener('pointerdown',pcPtrBtn,true);d.addEventListener('keydown',pcPtrBtn,true); /*pc-v12670*/""")
R("""function pcPresenterKeys(e){const k=e.key;if(e.ctrlKey||e.metaKey||e.altKey||e.target?.closest?.('input,textarea,select'))return;
 if(k==='Escape'){e.preventDefault();closePresentation();return;}
 if(k==='ArrowRight'||k==='PageDown'||k===' '){e.preventDefault();if(e.target?.closest?.('button')&&k===' ')return;navigateSibling(1);return;}
 if(k==='ArrowLeft'||k==='PageUp'){e.preventDefault();navigateSibling(-1);return;}
 if(k==='ArrowUp'){e.preventDefault();navigateParent();return;}if(k==='ArrowDown'){e.preventDefault();navigateBox(1);return;}
 if(/^[0-9]$/.test(k)){e.preventDefault();if(!e.repeat)(k==='0'?navigateHome():navigateBox(Number(k)));}}""",
  """function pcPresenterKeys(e){const k=e.key;if(e.ctrlKey||e.metaKey||e.altKey||e.target?.closest?.('input,textarea,select'))return;
 if(k==='Escape'){e.preventDefault();if(PC_GO.buf){pcGotoClear();return;}closePresentation();return;}
 pcPresentKey(e);} /*pc-v12670 발표 화면과 같은 넘김 키*/""")
R("""$('#presentationViewport').addEventListener('click',e=>{if(e.target.closest('video,audio'))return;const n=e.target.closest('[data-link-target]');if(n)navigateLinkedTarget(n.dataset.linkTarget,n.closest('[data-object-id]')?.dataset.objectId||null);});""",
  """$('#presentationViewport').addEventListener('click',e=>{if(e.target.closest('video,audio'))return;const n=e.target.closest('[data-link-target]');if(n){navigateLinkedTarget(n.dataset.linkTarget,n.closest('[data-object-id]')?.dataset.objectId||null);return;}pcPresentClick(e);});""")
R("""prev.disabled=!canPrev;next.disabled=!canNext;prev.title=canPrev?'이전 페이지 (←)':(hint||'첫 페이지입니다');next.title=canNext?'다음 페이지 (→)':(hint||'마지막 페이지입니다');""",
  """prev.disabled=!canPrev;next.disabled=!canNext;prev.title=canPrev?'이전 페이지 (← · PageUp · Backspace)':(hint||'첫 페이지입니다');next.title=canNext?'다음 페이지 (→ · Space · 클릭)':(hint||'마지막 페이지입니다');""")
R(""" {keys:'→ / ← / ↑ / ↓·1~9 / 0',when:'발표',does:'다음 / 이전 / 위 단계 / 하위 상자 / 처음',where:'pcKeyEditor'},""",
  """ {keys:'클릭·Space·Enter·→·PageDown·N·휠 아래 / ←·PageUp·Backspace·P·휠 위',when:'발표',does:'다음 / 이전 (목차 연결 문서는 같은 장 안에서)',where:'pcPresentKey'},
 {keys:'↑ / ↓',when:'발표',does:'목차 연결 문서: 위 단계 / 첫 카드 · 그 밖: 이전 / 다음',where:'pcPresentKey'},
 {keys:'Home / End · 0',when:'발표',does:'처음 / 끝 페이지 · 0: 처음',where:'pcPresentKey'},
 {keys:'1~9 · 번호+Enter',when:'발표',does:'카드 있는 쪽: 그 번호 카드로 / 카드 없는 쪽: 번호를 치고 Enter → 그 쪽으로',where:'pcPresentKey'},""")
R(""" {keys:'→ ← ↑ ↓ · Space · PageUp/PageDown · 1~9 / 0',when:'발표자 보기 창',does:'발표 화면 넘기기 (Esc: 발표 끝)',where:'pcPresenterKeys'}""",
  """ {keys:'발표와 같은 넘김 키',when:'발표자 보기 창',does:'발표 화면 넘기기 (Esc: 발표 끝)',where:'pcPresenterKeys'}""")
# 번호 안내: 발표 구역(진행 표시줄 근처)
R(""".presentation #presentationViewport{display:flex;justify-content:center;align-items:center;position:relative;flex:1;overflow:hidden}""",
  """.presentation #presentationViewport{display:flex;justify-content:center;align-items:center;position:relative;flex:1;overflow:hidden}
.pc-goto{position:fixed;left:50%;bottom:28px;z-index:2147483000;translate:-50% 0;padding:8px 16px;border-radius:999px;background:#0F172AE6;color:#fff;font:700 15px/1.4 "Noto Sans KR","Malgun Gothic",sans-serif;word-break:keep-all;box-shadow:0 6px 20px #0004;pointer-events:none;transition:opacity .14s ease,translate .14s ease}
@starting-style{.pc-goto{opacity:.4;translate:-50% 4px}}
@media(prefers-reduced-motion:reduce){.pc-goto{transition:none}}""")

# ── 새 함수들(앱 본체 끝, 글꼴 다시 맞춤 앞) ─────────────────────────────
R("""// Fonts may finish loading after the first layout pass. Refit sample text in""", r"""/* ═══ pc-v12670: 표 칸 맞춤 · 표 높이 자동 · 발표 넘김 키 · 숫자 배지 ═══ */
// 1) 표 칸 글자 맞춤
function pcQAlignHTML(kind){const t=kind==='table'?'표 칸 ':'글자 ',I={left:'M4 6h16M4 10h10M4 14h16M4 18h10',center:'M4 6h16M7 10h10M4 14h16M7 18h10',right:'M4 6h16M10 10h10M4 14h16M10 18h10'},K={left:'L',center:'E',right:'R'},A={left:'Left',center:'Center',right:'Right'},N={left:'왼쪽',center:'가운데',right:'오른쪽'};
 return '<span class="pc-qalign-group" role="group" aria-label="'+t+'맞춤">'+['left','center','right'].map(v=>'<button class="pc-qalign" data-action="textAlign'+A[v]+'" type="button" aria-pressed="false" title="'+t+N[v]+' 맞춤 (Ctrl+'+K[v]+')" aria-label="'+t+N[v]+' 맞춤"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="'+I[v]+'" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button>').join('')+'</span>';}
function pcAlignTable(){if(st.editing||st.selected.size!==1)return null;const o=obj();return o?.kind==='table'?o:null;}
function pcCellAlignNow(o){const a=st.tableActive?.id===o.id?st.tableActive:{row:0,col:0},s=o.table?.cellStyles?.[a.row+':'+a.col]||{};return {h:s.alignH||'center',v:s.alignV||'middle'};}
function pcCellAlignHTML(style,hasRange){const h=style?.alignH||'center',v=style?.alignV||'middle',who=hasRange?'선택 셀':'표 전체';
 const btn=(f,val,name,d,cur)=>'<button class="pc-qalign" type="button" data-action="pcTableAlign" data-align-field="'+f+'" data-align-value="'+val+'" aria-pressed="'+(cur===val)+'" title="'+who+' 글자 '+name+'" aria-label="'+name+'"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="'+d+'" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button>';
 return '<div class="pc-cell-align"><span class="pc-cell-align-name">'+who+' 글자 맞춤</span>'
  +'<span class="pc-qalign-group" role="group" aria-label="가로 맞춤">'+btn('alignH','left','왼쪽 맞춤','M4 6h16M4 10h10M4 14h16M4 18h10',h)+btn('alignH','center','가운데 맞춤','M4 6h16M7 10h10M4 14h16M7 18h10',h)+btn('alignH','right','오른쪽 맞춤','M4 6h16M10 10h10M4 14h16M10 18h10',h)+'</span>'
  +'<span class="pc-qalign-group" role="group" aria-label="세로 맞춤">'+btn('alignV','top','위 맞춤','M4 4h16M8 9h8M8 13h8',v)+btn('alignV','middle','세로 가운데 맞춤','M8 8h8M8 12h8M8 16h8',v)+btn('alignV','bottom','아래 맞춤','M8 11h8M8 15h8M4 20h16',v)+'</span></div>';}
function pcTableAlign(field,value){ /*고른 칸(없으면 표 전체). 가운데는 저장 안 함 → 옛 문서·기본 표 그대로*/
 if(field!=='alignH'&&field!=='alignV')return false;const o=obj();if(!o||o.kind!=='table')return false;
 const t0=o.table,r=selectedTableRange(o)||{r0:0,c0:0,r1:t0.cells.length-1,c1:(t0.cells[0]?.length||1)-1},val=value===(field==='alignH'?'center':'middle')?null:value;
 const a=document.activeElement,ed=a?.matches?.('#stageHost [data-cell-editable][contenteditable="true"]')?{row:a.dataset.tableRow,col:a.dataset.tableCol}:null;
 if(ed)commitActiveTableCell();
 const ok=mutate(()=>{const t=obj(o.id).table;for(let i=r.r0;i<=r.r1;i++)for(let j=r.c0;j<=r.c1;j++){const k=i+':'+j;
  if(val){(t.cellStyles||={})[k]||={};t.cellStyles[k][field]=val;}else if(t.cellStyles?.[k])delete t.cellStyles[k][field];}});
 highlightTableSelection();
 if(ed)$(`#stageHost .rv-object[data-object-id="${CSS.escape(o.id)}"] [data-table-row="${ed.row}"][data-table-col="${ed.col}"]`)?.dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true})); // 칸 편집 이어서
 return ok!==false;}
// 2) 표 높이 자동: 칸 내용이 다 보이는 줄 높이를 복제본으로 잼(화면의 표는 안 건드림)
function pcTableNatural(host){const t=host?.querySelector(':scope > .rv-data-table');if(!t)return null;
 const c=t.cloneNode(true);c.setAttribute('aria-hidden','true');c.classList.add('pc-table-measure');
 c.style.position='absolute';c.style.left='0';c.style.top='0';c.style.width='100%';c.style.height='auto';c.style.visibility='hidden';c.style.pointerEvents='none';
 for(const tr of c.rows)tr.style.height='';for(const x of c.querySelectorAll('[contenteditable],[tabindex]')){x.removeAttribute('contenteditable');x.removeAttribute('tabindex');}
 host.append(c);const k=host.offsetWidth?host.getBoundingClientRect().width/host.offsetWidth:1,rows=[...c.rows].map(tr=>tr.getBoundingClientRect().height/(k||1));c.remove();return rows;}
function pcTableFitRows(o,host){const base=o.table?.rowHeights||[],nat=pcTableNatural(host);if(!nat||nat.length!==base.length)return null;
 const want=base.map((p,i)=>{const a=p/100*o.h;return nat[i]>a+1.5?nat[i]:a;}),H=want.reduce((s,x)=>s+x,0);
 return H>o.h+1?{h:Math.ceil(H),rows:want.map(x=>x/H*100)}:null;}
function pcTableHost(id){return $(`#stageHost .rv-object[data-object-id="${CSS.escape(id)}"]`);}
function pcTableGrow(id){ /*내용이 넘치면 다른 줄은 그대로, 표 개체 높이만 늘림 · 같은 되돌리기 한 번(방금 바꾼 것과 함께)*/
 const o=obj(id);if(!o||o.kind!=='table')return false;const f=pcTableFitRows(o,pcTableHost(id));if(!f)return false;
 const oldH=o.h;o.h=f.h;o.table.rowHeights=f.rows;saveLocal();renderAll();pcTableGrowNote(obj(id),oldH);return true;}
function pcTableGrowNote(o,oldH){if(!o)return;const P=current(),r={x:o.x,y:o.y+oldH,w:o.w,h:o.h-oldH},big=x=>x.w>=1000&&x.h>=600;
 const hit=P.objects.filter(x=>x.id!==o.id&&!x.hidden&&!x.unplaced&&x.role!=='template-frame'&&x.role!=='template-decor'&&!big(x)&&x.x<r.x+r.w&&x.x+x.w>r.x&&x.y<r.y+r.h&&x.y+x.h>r.y).length;
 const out=o.y+o.h>790;
 if(hit||out)status('표가 내용에 맞춰 아래로 '+Math.round(o.h-oldH)+'px 늘었습니다 · '+(hit?'아래 개체 '+hit+'개와 겹칩니다':'')+(hit&&out?' · ':'')+(out?'페이지 아래로 넘칩니다':'')+' (Ctrl+Z: 되돌리기)');}
function pcTableGrowLive(cell){ /*편집 중: 글자를 칠 때마다 표 틀·선택 표시를 실제 크기에 맞춤(저장은 편집 끝에)*/
 const host=cell.closest('.rv-object.rv-table'),o=obj(host?.dataset.objectId);if(!o||o.kind!=='table')return;
 const f=pcTableFitRows(o,host),H=f?f.h:o.h,rows=f?f.rows:o.table.rowHeights,t=host.querySelector(':scope > .rv-data-table');if(!t)return;
 host.style.height=H+'px';[...t.rows].forEach((tr,i)=>{if(rows[i]!=null)tr.style.height=rows[i]+'%';});
 let y=0;host.querySelectorAll('.rv-table-row-grip').forEach((g,i)=>{y+=rows[i]||0;g.style.top=y+'%';});}
$('#stageHost').addEventListener('input',e=>{const c=e.target.closest?.('[data-cell-editable][contenteditable="true"]');if(c)pcTableGrowLive(c);});
window.pcTableGrow=pcTableGrow;
// 4) 발표 넘기기
const PC_GO={buf:'',timer:0,el:null,wheelAt:0,wheelSum:0,ptrBtn:null};
function pcPtrBtn(e){PC_GO.ptrBtn=e.type==='pointerdown'?(e.target.closest?.('button,a[href],[role=button],summary')||null):e.key==='Tab'?null:PC_GO.ptrBtn;} // 단추가 마우스로 눌렸는지(크롬은 키를 치면 :focus-visible이 돼 못 가림)
document.addEventListener('pointerdown',pcPtrBtn,true);document.addEventListener('keydown',pcPtrBtn,true);
function pcGotoClear(){PC_GO.buf='';clearTimeout(PC_GO.timer);PC_GO.el?.remove();PC_GO.el=null;}
function pcGotoMsg(doc,text,ms=4000){let el=PC_GO.el;if(!el||el.ownerDocument!==doc){el?.remove();el=doc.createElement('div');el.id='pcGoto';el.className='pc-goto';el.setAttribute('role','status');el.setAttribute('aria-live','polite');(doc===document?$('#presentation'):doc.body).append(el);PC_GO.el=el;}
 el.textContent=text;clearTimeout(PC_GO.timer);PC_GO.timer=setTimeout(pcGotoClear,ms);}
function pcPresentHasCards(){const p=st.project.pages.find(x=>x.id===st.presentId);return !!p&&navigationGroups(p).slice(0,NAV.MAX).length>0;}
function pcPresentKey(e){ /*발표 화면·발표자 보기 창 공통. 처리했으면 true*/
 const k=e.key,c=e.code,doc=e.target?.ownerDocument||document,edges=navigationTree().hasEdges,btn=e.target?.closest?.('button,a[href],[role=button],summary');
 if(/^[0-9]$/.test(k)){e.preventDefault();if(e.repeat)return true;
  if(!PC_GO.buf&&(k==='0'||pcPresentHasCards())){pcGotoClear();k==='0'?navigateHome():navigateBox(Number(k));return true;}
  if(PC_GO.buf.length<3)PC_GO.buf+=k;pcGotoMsg(doc,PC_GO.buf+'쪽으로 이동 · Enter');return true;}
 if(k==='Enter'&&PC_GO.buf){e.preventDefault();const n=Number(PC_GO.buf),P=st.project.pages;pcGotoClear();
  if(n>=1&&n<=P.length)slideTo(P[n-1].id);else pcGotoMsg(doc,n+'쪽은 없습니다 · 1~'+P.length+'쪽',1800);return true;}
 if((k===' '||k==='Enter')&&btn&&btn!==PC_GO.ptrBtn)return false; // 키보드(Tab)로 고른 단추는 그 단추대로 · 마우스로 누른 단추면 넘김
 const next=k===' '||k==='Enter'||k==='ArrowRight'||k==='PageDown'||c==='KeyN'||(!edges&&k==='ArrowDown');
 const prev=k==='ArrowLeft'||k==='PageUp'||k==='Backspace'||c==='KeyP'||(!edges&&k==='ArrowUp');
 if(next||prev){e.preventDefault();pcGotoClear();if(btn&&(k===' '||k==='Enter'))btn.blur();navigateSibling(next?1:-1);return true;}
 if(k==='ArrowUp'){e.preventDefault();pcGotoClear();navigateParent();return true;}
 if(k==='ArrowDown'){e.preventDefault();pcGotoClear();navigateBox(1);return true;}
 if(k==='Home'){e.preventDefault();pcGotoClear();navigateHome();return true;}
 if(k==='End'){e.preventDefault();pcGotoClear();const P=st.project.pages;slideTo(P[P.length-1].id);return true;}
 return false;}
function pcPresentClick(e){ /*빈 곳 클릭 = 다음 (연결 개체·영상·단추·글 고르기는 빼고)*/
 if(e.button!==0||e.defaultPrevented||e.target.closest?.('button,a[href],input,select,textarea,label,[data-action],[contenteditable="true"]'))return;
 if(String(getSelection?.()||'').trim())return;pcGotoClear();navigateSibling(1);}
$('#presentation').addEventListener('wheel',e=>{ /*휠 한 번 굴림 = 한 쪽 (트랙패드 관성은 0.5초 묶음)*/
 if(e.ctrlKey||$('#presentation').hidden||!e.deltaY)return;
 for(let el=e.target;el&&el!==e.currentTarget;el=el.parentElement){if(el.scrollHeight>el.clientHeight+1&&/(auto|scroll)/.test(getComputedStyle(el).overflowY))return;}
 e.preventDefault();const now=performance.now();if(now-PC_GO.wheelAt<500)return;
 if(Math.sign(PC_GO.wheelSum)!==Math.sign(e.deltaY))PC_GO.wheelSum=0;PC_GO.wheelSum+=e.deltaMode?e.deltaY*40:e.deltaY;
 if(Math.abs(PC_GO.wheelSum)<40)return;const d=PC_GO.wheelSum>0?1:-1;PC_GO.wheelSum=0;PC_GO.wheelAt=now;pcGotoClear();navigateSibling(d);},{passive:false});
// 5) 숫자 배지(편집 화면): 그 연결 개체를 고르거나 마우스를 올릴 때만
function pcNavBadgeOn(target){if(!target)return false;if(st.pcNavHover===target)return true;for(const id of st.selected)if(obj(id)?.linkTo===target)return true;return false;}
function pcNavBadgeSync(){for(const b of document.querySelectorAll('#stageHost .rv-navigation-number[data-nav-target]'))b.classList.toggle('pc-nav-on',pcNavBadgeOn(b.dataset.navTarget));}
$('#stageHost').addEventListener('pointerover',e=>{const t=e.target.closest?.('.rv-object[data-link-target]')?.dataset.linkTarget||'';if(t!==(st.pcNavHover||'')){st.pcNavHover=t;pcNavBadgeSync();}});
$('#stageHost').addEventListener('pointerleave',()=>{if(st.pcNavHover){st.pcNavHover='';pcNavBadgeSync();}});
EXT.on('afterMark',pcNavBadgeSync);

// Fonts may finish loading after the first layout pass. Refit sample text in""")


# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.66.0 · 메뉴 전환 흐름·지움 복원 고정·배경 그라데이션·그래프 그림 고르기·Enter 줄바꿈·간편바 정리';", "const BUILD_VERSION='PageCraft v12.67.0 · 표 칸 맞춤·표 높이 자동·발표 넘김 키·숫자 배지 숨김';")
R('Jungmin Jo · PageCraft v12.66.0</span>', 'Jungmin Jo · PageCraft v12.67.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
