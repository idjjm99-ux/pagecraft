"""PageCraft v12.66.0 — 메뉴 전환 흐름·지움 복원 고정·배경 그라데이션·그래프 그림 고르기·Enter 줄바꿈·간편바 정리
기준: v12.65.0 Lite.
 1) 지움 복원 단추: 늘 제자리, 되살릴 게 없으면 꺼짐(숨기지 않음). 고른 개체 여럿이면 모두 되살림
 2) 페이지 배경 그라데이션: 위 도구줄 '페이지 배경' 옆 단추 + 설정 찾기 항목
 3) 그래프·흐름도 고르기 창: 글자 툴팁 대신 작은 그림, 짧은 이름, '그래프'·'업무 흐름도' 구역 제목
 4) 양식 도형(목차·순환·타임라인·다각형) 글: Enter 새 줄이 옆으로 붙거나 위로 뜨던 것 → 아래로 차례로(가운데 맞춤 유지)
 5) 표 칸: 편집 중 Enter = 칸 안 줄바꿈, Ctrl+Enter·Esc = 편집 끝. 칸 글의 줄바꿈이 화면에도 보임
 6) 그래프 간편바 '📋 붙여넣기' 단추 → 엑셀 붙여넣기 방법 창(번호 순서·예시 표·규칙)
 7) 타임라인 2열 → 1열로 되돌리면 이음선이 끊기던 것 → 실제 칸 위치로 판단해 한 줄
 8) 간편바 높이 정리(잠금 58→44, 단추 49→44, 단계 단추 납작한 한 줄) · 배치 단추 ⇄ → 칸 모양 그림
 9) 문장 배치: 앱 화면 글 단어 단위 줄바꿈(슬라이드 본문은 그대로), 흐름도·붙여넣기·배치 안내 번호·문장 단위
10) 메뉴 전환: 설정 칸이 통째로 바뀌면 탭은 옆으로 미끄러짐, 칸이 생기고 없어지면 접힘처럼 늘고 줆.
    간편바·고르기 창·설명 창은 나타날 때 살짝 떠오르고 사라질 때 흐려짐(처음부터 클릭 가능, 사라지면 바로 손 뗌)
Usage: python3 -I patch/patch_v12660.py <PageCraft_v12.65.0_Lite.html> <out.html>"""
import re, sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.65.0 · 편집 막대 본문 가림 수정 · 작은 화면 좌우 패널 접기'" in html, 'needs v12.65.0'
assert 'pc-v12660' not in html, 'already patched'

# ── 1) 지움 복원 단추: 고정 + 꺼짐/켜짐 ─────────────────────────────
R("""const restoreTool=document.querySelector('[data-action=restoreErased]');
 if(restoreTool)restoreTool.hidden=!selected().some(o=>Array.isArray(o.eraseStrokes)&&o.eraseStrokes.length>0);
 const bar=$(""", """pcEraseSync();
 const bar=$(""")
R("""const eraseRestore=$('[data-action="restoreErased"]');if(eraseRestore)eraseRestore.disabled=!o||!(o.eraseStrokes||[]).length;""",
  """pcEraseSync();""")
R("""if(b&&st.eraserMode){const o=lastErased();b.disabled=!o?.eraseStrokes?.length;b.hidden=!o?.eraseStrokes?.length;}""",
  """if(b)pcEraseSync();""")
R("""EXT.on('afterQuickBar',()=>{if(st.eraserMode){const o=lastErased(),b=$('[data-action=restoreErased]');if(b&&o?.eraseStrokes?.length)b.hidden=false;}});""",
  """EXT.on('afterQuickBar',()=>pcEraseSync());""")
R("""function restoreErased(){const o=obj()||(st.eraserMode&&st.lastEraseId?current().objects.find(x=>x.id===st.lastEraseId):null);if(!o?.eraseStrokes?.length)return;
 mutate(()=>{o.eraseStrokes=[];});
}""", """function pcEraseTodo(){ /*pc-v12660 되살릴 대상: 고른 개체 중 지운 자국 있는 것 → 없으면 지우개 쓰는 중 마지막으로 지운 개체*/
 const has=o=>Array.isArray(o?.eraseStrokes)&&o.eraseStrokes.length>0,list=selected().filter(has);if(list.length)return list;
 const last=st.eraserMode&&st.lastEraseId?current().objects.find(x=>x.id===st.lastEraseId):null;return has(last)?[last]:[];
}
function pcEraseSync(){ /*pc-v12660 단추는 늘 제자리 · 되살릴 게 없으면 꺼짐(숨기지 않음)*/
 const b=document.querySelector('[data-action=restoreErased]');if(!b)return;const n=pcEraseTodo().length;
 b.hidden=false;b.disabled=!n;b.title=n?'지움 복원 — 지우개로 지운 부분 되살리기':'지움 복원 — 지우개로 지운 개체를 고르면 켜짐';
}
function restoreErased(){const list=pcEraseTodo();if(!list.length)return;
 mutate(()=>{for(const o of list)o.eraseStrokes=[];});pcEraseSync();
}""")

# 위 도구줄 1줄 유지(1366·1440): 지움 복원 = 지우개 묶음 안 작은 그림 단추(크기 고르기 옆), 테마 칸 폭 줄임
R("""<button class="tool-btn" data-action="restoreErased" data-target="object" title="지우개로 지운 부분 되살리기">↺ <small>지움 복원</small></button>""",
  """<button class="tool-btn pc-erase-restore" data-action="restoreErased" data-target="object" aria-label="지움 복원" title="지움 복원 — 지우개로 지운 부분 되살리기">↺ <small>지움 복원</small></button>""")
R("""#app .ribbon .tool-btn.pc-align-btn{min-width:26px;width:26px;min-height:22px;height:22px;padding:0;border-radius:6px}""",
  """#app .ribbon .tool-btn.pc-align-btn{min-width:26px;width:26px;min-height:22px;height:22px;padding:0;border-radius:6px}
#app .ribbon .tool-btn.pc-erase-restore{min-width:32px;width:32px;min-height:32px;height:32px;padding:0;align-self:center;border-color:#CFDAE8}
#app .ribbon .tool-btn.pc-erase-restore small{display:none}""")
# 테마 칸만 1599px 이하에서 150px(지움 복원·그라데이션 단추 자리). 나머지(적용 범위 칸 96px·지우개 '크기' 글씨 숨김)는 원래대로 1439px 이하
R("""@media(max-width:1439px){#app .ribbon select#themeSelect{min-width:170px;max-width:170px}""",
  """@media(max-width:1599px){#app .ribbon select#themeSelect{min-width:150px;max-width:150px}}@media(max-width:1439px){""")

# ── 2) 페이지 배경 그라데이션: '페이지 배경' 칸 안 그라데이션 견본 단추 · 설정 찾기 ──
R("""페이지 배경<input id="pageBgColor" aria-label="페이지 배경색" type="color" value="#FFFFFF"/></label>""",
  """페이지 배경<input id="pageBgColor" aria-label="페이지 배경색" type="color" value="#FFFFFF"/><button type="button" class="pc-page-grad" data-action="pcPageGradient" aria-label="페이지 배경 그라데이션" title="페이지 배경 그라데이션 — 두 색이 이어지는 배경"></button></label>""")
R(""".ribbon .rv-color-scope input[type=color]{width:27px!important;height:25px!important;padding:1px;border:1px solid #B5C7D8!important;border-radius:4px;box-shadow:none;}""",
  """.ribbon .rv-color-scope input[type=color]{width:27px!important;height:25px!important;padding:1px;border:1px solid #B5C7D8!important;border-radius:4px;box-shadow:none;}
.ribbon .rv-color-scope .pc-page-grad{width:27px;height:25px;flex:none;margin-left:-2px;padding:0;border:1px solid #CBD5E1;border-radius:7px;background:linear-gradient(135deg,#426BA4 0%,#9DBAD8 55%,#EEF4FA 100%);cursor:pointer}
.ribbon .rv-color-scope .pc-page-grad:hover,.ribbon .rv-color-scope .pc-page-grad:focus-visible{box-shadow:0 0 0 2px #BFDBFE;outline:0}""")
R("""case 'unifiedGradient':openUnifiedGradient(event.target);break;""",
  """case 'unifiedGradient':openUnifiedGradient(event.target);break;case 'pcPageGradient':openUnifiedGradient(event.target);st.gradientTarget='page';renderUnifiedGradientPanel();break; /*pc-v12660 페이지 배경 그라데이션 바로 열기*/""")
R(""" ['그라데이션','간편편집바 › ⋯ 더보기','그라데이션 두 색 이어지는 색','object','','@qb:[data-action=unifiedGradient]'],
""", """ ['그라데이션','간편편집바 › ⋯ 더보기','그라데이션 두 색 이어지는 색','object','','@qb:[data-action=unifiedGradient]'],
 ['페이지 배경 그라데이션','위 도구줄 › 페이지 배경 옆','그라데이션 배경 두 색 이어지는 색 페이지 바탕','page','','@pagegrad'],
""")
R("""if(target==='@fontmanager'){if(typeof ufShowManager==='function')ufShowManager();return;}""",
  """if(target==='@fontmanager'){if(typeof ufShowManager==='function')ufShowManager();return;}
 if(target==='@pagegrad'){$('.ribbon [data-action=pcPageGradient]')?.click();return;}""")

# ── 3) 그래프·흐름도 고르기 창: 작은 그림 ────────────────────────────
R("""['bar','막대 그래프'],['line','꺾은선 그래프'],['pie','원형 그래프'],['hbar','가로 막대 그래프'],['stack','누적 막대 그래프'],['combo','막대+선 혼합 그래프'],['donut','도넛 그래프'],['gantt','일정·간트 그래프'],['flow-yesno','흐름도 · Yes/No 판단'],['flow-merge','흐름도 · 분기 후 합류'],['flow-loop','흐름도 · 보완 후 재검토'],['flow-linear','흐름도 · 단순 세로 절차']]""",
  """['bar','막대'],['line','꺾은선'],['pie','원형'],['hbar','가로 막대'],['stack','누적 막대'],['combo','막대+선'],['donut','도넛'],['gantt','일정·간트'],['flow-yesno','Yes/No 판단'],['flow-merge','분기 후 합류'],['flow-loop','보완·재검토'],['flow-linear','세로 절차']]""")
R("""choices.replaceChildren();""", """choices.replaceChildren();panel.classList.toggle('pc-pick-chart',kind==='chart');""")
R(""" for(const [value,label] of entries){const b=document.createElement('button');b.type='button';b.dataset.placementOption=value;b.title=label;""",
  """ for(const [value,label] of entries){const b=document.createElement('button');b.type='button';b.dataset.placementOption=value; /*pc-v12660 글자가 이미 보이므로 같은 글자 툴팁 없음*/
   if(kind==='chart'){if(value==='bar'||value==='flow-yesno'){const cap=document.createElement('div');cap.className='pc-pick-cap';cap.textContent=value==='bar'?'그래프':'업무 흐름도';choices.append(cap);}
    b.setAttribute('aria-label',value.startsWith('flow-')?'업무 흐름도 · '+label:label+' 그래프');const pv=document.createElement('div');pv.className='pc-chart-pv';pv.setAttribute('aria-hidden','true');pv.innerHTML=PC_CHART_PV[value]||'';b.append(pv);}""")
R("""function showPlacement(kind,anchor){""", """const PC_CHART_PV=(()=>{ /*pc-v12660 그래프·흐름도 고르기 창 작은 그림(48×32)*/
 const S=b=>`<svg viewBox="0 0 48 32">${b}</svg>`,A='#2788CF',B='#F59E0B',L='#BFDCF5',K='#4A7493',base='<path d="M4 28.5h40" stroke="#4A7493" stroke-width="1.4"/>';
 const box=(x,y,w=12,h=6,f='#EAF2FA')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="1.6" fill="${f}" stroke="${K}" stroke-width="1.2"/>`,ln=d=>`<path d="${d}" fill="none" stroke="${K}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>`,dia=(x,y)=>`<path d="M${x} ${y-4.5}l6 4.5-6 4.5-6-4.5z" fill="#FDE68A" stroke="${K}" stroke-width="1.2" stroke-linejoin="round"/>`;
 return {
  bar:S(base+`<rect x="8" y="17" width="6" height="11" rx="1" fill="${A}"/><rect x="17" y="9" width="6" height="19" rx="1" fill="${A}"/><rect x="26" y="13" width="6" height="15" rx="1" fill="${A}"/><rect x="35" y="5" width="6" height="23" rx="1" fill="${A}"/>`),
  line:S(base+`<polyline points="7,23 16,15 25,18 34,9 41,5" fill="none" stroke="${A}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="16" cy="15" r="2" fill="${A}"/><circle cx="34" cy="9" r="2" fill="${A}"/>`),
  pie:S(`<circle cx="24" cy="16" r="12" fill="${L}"/><path d="M24 16V4a12 12 0 0 1 11.4 15.7z" fill="${A}"/><path d="M24 16l11.4 3.7A12 12 0 0 1 27 27.6z" fill="${B}"/>`),
  hbar:S(`<path d="M8.5 3v26" stroke="${K}" stroke-width="1.4"/><rect x="9" y="5" width="28" height="5" rx="1" fill="${A}"/><rect x="9" y="13" width="19" height="5" rx="1" fill="${A}"/><rect x="9" y="21" width="33" height="5" rx="1" fill="${A}"/>`),
  stack:S(base+`<rect x="9" y="17" width="7" height="11" fill="${A}"/><rect x="9" y="11" width="7" height="6" fill="${B}"/><rect x="20.5" y="13" width="7" height="15" fill="${A}"/><rect x="20.5" y="6" width="7" height="7" fill="${B}"/><rect x="32" y="15" width="7" height="13" fill="${A}"/><rect x="32" y="10" width="7" height="5" fill="${B}"/>`),
  combo:S(base+`<rect x="8" y="16" width="6" height="12" rx="1" fill="${L}"/><rect x="17" y="11" width="6" height="17" rx="1" fill="${L}"/><rect x="26" y="14" width="6" height="14" rx="1" fill="${L}"/><rect x="35" y="8" width="6" height="20" rx="1" fill="${L}"/><polyline points="11,14 20,8 29,11 38,5" fill="none" stroke="${B}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>`),
  donut:S(`<circle cx="24" cy="16" r="10" fill="none" stroke="${L}" stroke-width="6"/><path d="M24 6a10 10 0 0 1 9.5 13.1" fill="none" stroke="${A}" stroke-width="6"/><path d="M33.5 19.1A10 10 0 0 1 24 26" fill="none" stroke="${B}" stroke-width="6"/>`),
  gantt:S(`<path d="M5 3.5v25M5 28.5h39" stroke="${K}" stroke-width="1.2"/><path d="M17 4v24M29 4v24" stroke="#D7E3EE" stroke-width="1"/><rect x="7" y="6" width="15" height="5" rx="1.5" fill="${A}"/><rect x="16" y="13.5" width="17" height="5" rx="1.5" fill="${B}"/><rect x="28" y="21" width="14" height="5" rx="1.5" fill="${A}"/>`),
  'flow-yesno':S(box(18,1)+ln('M24 7v3')+dia(24,14.5)+ln('M18 14.5h-8v5M30 14.5h8v5')+box(4,19.5)+box(32,19.5)),
  'flow-merge':S(box(18,1,12,5)+ln('M24 6v2.5M12 8.5h24M12 8.5v3M36 8.5v3')+box(6,11.5,12,5)+box(30,11.5,12,5)+ln('M12 16.5v3M36 16.5v3M12 19.5h24M24 19.5v6')+box(18,25.5,12,5)),
  'flow-loop':S(box(6,3)+ln('M18 6h5')+box(23,3)+ln('M29 9v3.5')+dia(29,17)+ln('M23 17H12V9.5M35 17h6v8')+'<path d="M10.2 11.5l1.8-2.6 1.8 2.6" fill="none" stroke="#4A7493" stroke-width="1.2" stroke-linejoin="round"/>'+box(35,25,10,5)),
  'flow-linear':S(box(17,1,14,6)+ln('M24 7v3.5')+box(17,10.5,14,6)+ln('M24 16.5v3.5')+box(17,20,14,6)+'<path d="M22.2 8.8 24 10.5l1.8-1.7M22.2 18.3 24 20l1.8-1.7" fill="none" stroke="#4A7493" stroke-width="1.2"/>')
 };})();
function showPlacement(kind,anchor){""")

# ── 4) 양식 도형 Enter: 가로 배치(flex) → 블록 + 세로 가운데(align-content) ──
R(""".rv-adaptive-entry>.rv-text-content{padding:var(--rv-layout-padding,6px) 12px!important;line-height:1.2!important;display:flex;align-items:center;white-space:pre-wrap;}""",
  """.rv-adaptive-entry>.rv-text-content{padding:var(--rv-layout-padding,6px) 12px!important;line-height:1.2!important;display:block;align-content:center;white-space:pre-wrap;}
html.pc-old-align .rv-adaptive-entry>.rv-text-content{display:flex;align-items:center}""")
R(""".rv-cycle-step>.rv-text-content{display:flex;align-items:center;justify-content:center;text-align:center;padding:17% 15%!important;line-height:1.2;}""",
  """.rv-cycle-step>.rv-text-content{display:block;align-content:center;text-align:center;padding:17% 15%!important;line-height:1.2;}
html.pc-old-align .rv-cycle-step>.rv-text-content{display:flex;align-items:center;justify-content:center}""")
R(""".rv-timeline-step>.rv-text-content{display:flex;align-items:center;padding:0 16px;line-height:1.25}""",
  """.rv-timeline-step>.rv-text-content{display:block;align-content:center;padding:0 16px;line-height:1.25}
html.pc-old-align .rv-timeline-step>.rv-text-content{display:flex;align-items:center}""")
R(""".rv-object.rv-polygon-shape>.rv-text-content{position:absolute!important;inset:0;z-index:2;display:flex;align-items:center;justify-content:center;padding:11% 18%;overflow:hidden;text-align:center;overflow-wrap:anywhere;}""",
  """.rv-object.rv-polygon-shape>.rv-text-content{position:absolute!important;inset:0;z-index:2;display:block;align-content:center;padding:11% 18%;overflow:hidden;text-align:center;overflow-wrap:anywhere;}
html.pc-old-align .rv-object.rv-polygon-shape>.rv-text-content{display:flex;align-items:center;justify-content:center}""")
# 블록 세로 가운데(align-content)는 Chrome·Edge 123 이상. 안 되는 브라우저(업데이트 늦은 내부망 PC 등)면 예전 flex로.
# HTML 저장은 지금 문서를 그대로 복제 → 표시 클래스가 따라가도 열 때마다 다시 판단(toggle)
R("""<script id="rv-app-v11">/* Page Workshop Revival app (v11): UI/event orchestration. Pure layout math lives in RLayout. Renderer remains RView. */
(function(){'use strict';
""", """<script id="rv-app-v11">/* Page Workshop Revival app (v11): UI/event orchestration. Pure layout math lives in RLayout. Renderer remains RView. */
(function(){'use strict';
(()=>{try{const d=document.createElement('div'),c=document.createElement('i');d.style.cssText='position:absolute;left:-99px;top:0;visibility:hidden;display:block;align-content:center;width:8px;height:40px';c.style.cssText='display:block;height:10px';d.append(c);document.body.append(d);const ok=c.offsetTop>5;d.remove();document.documentElement.classList.toggle('pc-old-align',!ok);}catch(e){}})(); /*pc-v12660 옛 브라우저: 블록 세로 가운데 안 되면 flex*/
""")

# ── 5) 표 칸: 편집 중 Enter = 줄바꿈 ─────────────────────────────────
R("""  if(e.key==='Enter'||(!editing&&e.key==='F2')){
   e.preventDefault();e.stopPropagation();if(!editing)startCellEditing(cell);else{cell.blur();findCell(id,row,col)?.focus({preventScroll:true});}return;
  }""", """  if(editing&&e.key==='Enter'&&!e.ctrlKey&&!e.metaKey){e.preventDefault();e.stopPropagation();document.execCommand('insertLineBreak');return;} /*pc-v12660 칸 편집 중 Enter = 칸 안 줄바꿈 · Ctrl+Enter·Esc = 편집 끝*/
  if(e.key==='Enter'||(!editing&&e.key==='F2')){
   e.preventDefault();e.stopPropagation();if(!editing)startCellEditing(cell);else{cell.blur();findCell(id,row,col)?.focus({preventScroll:true});}return;
  }""")
# 칸이 이미 포커스면 focus()가 아무 일도 안 해 커서가 칸 밖에 남음(설정 찾기 뒤 등) → 입력이 버려짐. 커서를 칸 끝에 둠
R("""cell.dataset.editStart=cell.innerText;cell.contentEditable='true';cell.classList.add('cell-writing');cell.focus({preventScroll:true});""",
  """cell.dataset.editStart=cell.innerText;cell.contentEditable='true';cell.classList.add('cell-writing');cell.focus({preventScroll:true});
   {const sel=getSelection();if(!sel.rangeCount||!cell.contains(sel.anchorNode)){const r=document.createRange();r.selectNodeContents(cell);r.collapse(false);sel.removeAllRanges();sel.addRange(r);}} /*pc-v12660 커서를 칸 안에*/""")
# 칸 끝 Enter: 크롬이 자리 표시 줄을 하나 더 넣어 저장값에 \n이 남던 것 → 끝 빈 줄은 저장 때 지움. 안 고쳤으면 저장값 그대로
R("""value=cell.innerText;
  cell.contentEditable='false';cell.classList.remove('cell-writing');delete cell.dataset.editStart;
  const o=obj(id);if(o&&o.table?.cells?.[row]?.[col]!==value)mutate(()=>{obj(id).table.cells[row][col]=value;});""",
  """raw=cell.innerText,value=raw===cell.dataset.editStart?null:raw.replace(/\\n+$/,''); /*pc-v12660 끝 빈 줄 지움 · 안 고쳤으면 그대로*/
  cell.contentEditable='false';cell.classList.remove('cell-writing');delete cell.dataset.editStart;
  const o=obj(id);if(o&&value!==null&&o.table?.cells?.[row]?.[col]!==value)mutate(()=>{obj(id).table.cells[row][col]=value;});""")
R(""".rv-table .rv-data-table th,.rv-table .rv-data-table td{padding:5px 8px;white-space:normal;""",
  """.rv-table .rv-data-table th,.rv-table .rv-data-table td{padding:5px 8px;white-space:pre-line;""")
R("""{keys:'Enter·F2 / Esc / Tab·Shift+Tab',when:'표 셀',does:'셀 편집 / 편집 끝(저장) / 다음·이전 셀',where:'installStageTableEvents'},""",
  """{keys:'Enter·F2 / Enter(편집 중) / Ctrl+Enter·Esc / Tab·Shift+Tab',when:'표 셀',does:'셀 편집 / 칸 안 줄바꿈 / 편집 끝(저장) / 다음·이전 셀',where:'installStageTableEvents'},""")

# ── 6) 그래프 붙여넣기 설명 ─────────────────────────────────────────
R("""<p class="inspector-tip"><b>가장 쉬운 방법:</b> 엑셀에서 표를 복사 → 이 그래프를 선택 → <b>Ctrl+V</b>. 첫 열은 항목 이름, 오른쪽 열은 숫자(최대 6개 계열). 첫 줄이 글자면 계열 이름이 됩니다. 1,240 · 89% · ₩3,000 · (120) 같은 숫자도 읽습니다.</p>""",
  """<ol class="pc-steps"><li>엑셀에서 표를 복사합니다.</li><li>이 그래프를 선택합니다.</li><li><b>Ctrl+V</b>를 누릅니다.</li></ol><p class="inspector-tip">첫 열은 항목 이름, 오른쪽 열은 숫자입니다(계열 최대 6개).<br>첫 줄이 글자면 계열 이름이 됩니다.<br>1,240 · 89% · ₩3,000 · (120) 같은 숫자도 읽습니다.</p>""")
R("""b.title='상세 설정의 그래프 수치(데이터) 칸으로 이동';b.textContent='📊 수치';pay.insertBefore(b,pay.children[1]||null);});""",
  """b.title='상세 설정의 그래프 수치(데이터) 칸으로 이동';b.textContent='📊 수치';pay.insertBefore(b,pay.children[1]||null);});
/*pc-v12660 그래프 간편바 [📋 붙여넣기] → 엑셀 붙여넣기 방법 창(번호 순서 · 예시 표 · 규칙)*/
EXT.on('afterQuickBar',()=>{const bar=$('#quickBar');if(!bar)return;bar.querySelector('[data-action=pcPasteHelp]')?.remove();
 const o=selected().length===1?obj():null;if(!o||o.kind!=='chart'||bar.hidden||st.drag){const ph=$('#pcPasteHelp');if(ph&&!o)ph.hidden=true;return;}
 const b=document.createElement('button');b.type='button';b.dataset.action='pcPasteHelp';b.className='pc-chart-data-btn';b.title='엑셀 표를 그래프에 붙여넣는 방법';b.textContent='📋 붙여넣기';
 const data=bar.querySelector('[data-action=pcChartData]');if(data)data.after(b);else (bar.querySelector('.quick-payload')||bar).append(b);});
function pcPasteHelp(anchor){let pop=$('#pcPasteHelp');
 if(!pop){pop=document.createElement('section');pop.id='pcPasteHelp';pop.className='pc-paste-help';pop.hidden=true;pop.setAttribute('role','dialog');pop.setAttribute('aria-label','엑셀 표를 그래프에 붙여넣기');
  pop.innerHTML=`<div class="pc-ph-head"><b>엑셀 표를 그래프에 붙여넣기</b><button type="button" class="pc-ph-x" data-pc-ph="close" aria-label="닫기">✕</button></div>
<ol class="pc-steps"><li>엑셀에서 표 범위를 끌어 고른 뒤 <kbd>Ctrl</kbd>+<kbd>C</kbd>를 누릅니다.</li><li>여기서 그래프를 한 번 클릭해 고릅니다.</li><li><kbd>Ctrl</kbd>+<kbd>V</kbd>를 누르면 수치가 바로 바뀝니다.</li></ol>
<table class="pc-ph-ex" aria-label="예시 표"><tr><th>항목</th><th>매출</th><th>비용</th></tr><tr><th>1월</th><td>120</td><td>80</td></tr><tr><th>2월</th><td>140</td><td>90</td></tr></table>
<ul class="pc-ph-rules"><li>첫 열은 항목 이름, 오른쪽 열은 숫자입니다(계열 최대 6개).</li><li>첫 줄이 글자면 계열 이름이 됩니다.</li><li>1,240 · 89% · ₩3,000 · (120) 같은 숫자도 읽습니다.</li><li>잘못 붙였으면 <kbd>Ctrl</kbd>+<kbd>Z</kbd>로 되돌립니다.</li></ul>
<div class="pc-ph-act"><button type="button" data-pc-ph="box">글로 붙여넣는 칸 열기</button><button type="button" data-pc-ph="close">닫기</button></div>`;
  document.body.append(pop);}
 if(!pop.hidden){pop.hidden=true;return;}
 const r=anchor?.getBoundingClientRect?.()||{left:300,bottom:120,top:120};pop.hidden=false;const h=pop.offsetHeight,w=pop.offsetWidth;
 pop.style.left=Math.max(8,Math.min(window.innerWidth-w-8,r.left-40))+'px';pop.style.top=(r.bottom+8+h<=window.innerHeight-8?r.bottom+8:Math.max(8,r.top-h-8))+'px';
}
document.addEventListener('click',e=>{const t=e.target;
 if(t.closest?.('[data-action=pcPasteHelp]')){e.preventDefault();e.stopPropagation();pcPasteHelp(t.closest('[data-action=pcPasteHelp]'));return;}
 const act=t.closest?.('#pcPasteHelp [data-pc-ph]');if(act){e.preventDefault();$('#pcPasteHelp').hidden=true;
  if(act.dataset.pcPh==='box'){const sec=openInspector('object','chart');const d=(sec||$('#inspector')).querySelector('details.rv-chart-paste');if(d){d.open=true;requestAnimationFrame(()=>{d.scrollIntoView({block:'nearest'});d.querySelector('textarea')?.focus({preventScroll:true});});}}}},true);
document.addEventListener('pointerdown',e=>{const pop=$('#pcPasteHelp');if(pop&&!pop.hidden&&!e.target.closest?.('#pcPasteHelp,[data-action=pcPasteHelp]'))pop.hidden=true;},true);""")
R("""if(!$('#symbolPicker').hidden){$('#symbolPicker').hidden=true;e.preventDefault();return;}if(st.placement||""",
  """if(!$('#symbolPicker').hidden){$('#symbolPicker').hidden=true;e.preventDefault();return;}if($('#pcPasteHelp')&&!$('#pcPasteHelp').hidden){$('#pcPasteHelp').hidden=true;e.preventDefault();return;}if(st.placement||""")
R("""does:'지우개 그리기 → 지우개 끄기 → 기호 창 → 배치 취소 → 글 편집 끝(저장) → 메뉴 닫기 (앞에서부터 하나만)'""",
  """does:'지우개 그리기 → 지우개 끄기 → 기호 창 → 붙여넣기 설명 → 배치 취소 → 글 편집 끝(저장) → 메뉴 닫기 (앞에서부터 하나만)'""")

# ── 7) 타임라인 이음선: 실제 칸 위치로 판단 ───────────────────────────
R("""const steps=page.objects.filter(o=>o.role==='timeline-step'),columns=[...new Set(steps.map(o=>o.layoutColumn||0))];
  for(const col of columns){const group=steps.filter(o=>(o.layoutColumn||0)===col),first=group[0],last=group.at(-1),""",
  """const steps=page.objects.filter(o=>o.role==='timeline-step'),byCol=new Map(); /*pc-v12660 2열→1열로 되돌린 뒤 남은 칸 번호는 무시: 칸들이 실제로 옆에 놓였을 때만 이음선을 나눔*/
  for(const o of steps){const c=o.layoutColumn||0;if(!byCol.has(c))byCol.set(c,[]);byCol.get(c).push(o);}
  const xs=[...byCol.values()].map(g=>Math.min(...g.map(o=>o.x))),groups=xs.length>1&&Math.max(...xs)-Math.min(...xs)>40?[...byCol.values()]:[steps];
  for(const g0 of groups){const group=[...g0].sort((a,b)=>a.y-b.y),first=group[0],last=group.at(-1),""")

# ── 8) 간편바 높이 정리 · 배치 단추 모양 ─────────────────────────────
R("""#quickBar{min-height:64px!important;box-sizing:border-box!important;overflow:visible!important}""",
  """#quickBar{min-height:54px!important;box-sizing:border-box!important;overflow:visible!important}""")
R("""height:58px!important;min-height:58px!important;box-sizing:border-box!important;padding:4px!important;gap:3px!important}""",
  """height:44px!important;min-height:44px!important;box-sizing:border-box!important;padding:4px!important;gap:3px!important}""")
R("""#quickBar .quick-payload button[data-action]:not(.text-swatch){display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:49px;""",
  """#quickBar .quick-payload button[data-action]:not(.text-swatch){display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:44px;""")
R("""#quickBar .quick-payload button.text-swatch{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:35px;min-height:49px;""",
  """#quickBar .quick-payload button.text-swatch{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:35px;min-height:44px;""")
R("""#quickBar .quick-payload button.quick-underline{display:grid!important;grid-template-rows:22px 12px!important;justify-items:center!important;align-content:center!important;gap:5px!important;min-height:49px!important;""",
  """#quickBar .quick-payload button.quick-underline{display:grid!important;grid-template-rows:22px 12px!important;justify-items:center!important;align-content:center!important;gap:4px!important;min-height:44px!important;""")
R("""  min-width:48px;min-height:49px;gap:3px;padding:3px 4px;
  border-radius:6px;cursor:pointer;""",
  """  min-width:48px;min-height:44px;gap:3px;padding:2px 4px;
  border-radius:6px;cursor:pointer;""")
# 맞춤 묶음(28px 단추)이 일반 단추 높이 규칙(44px)에 끌려 길쭉해지던 것 → 제 크기(같은 무게 선택자 + 뒤쪽 규칙)
R(""".quick-bar .pc-qalign-group .pc-qalign{display:inline-flex;""",
  """#quickBar .quick-payload .pc-qalign-group button.pc-qalign{display:inline-flex;""")
R(""".quick-bar .pc-qalign-group .pc-qalign:hover{""", """#quickBar .quick-payload .pc-qalign-group button.pc-qalign:hover{""")
R(""".quick-bar .pc-qalign-group .pc-qalign[aria-pressed="true"]{""", """#quickBar .quick-payload .pc-qalign-group button.pc-qalign[aria-pressed="true"]{""")
R("""#quickBar .pc-step-btn{font-weight:800!important;color:#0f5132!important;background:#ecfdf3!important;border:1px solid #9fd8b6!important;border-radius:8px!important;white-space:nowrap}""",
  """#quickBar .pc-step-btn{font-weight:800!important;color:#0f5132!important;background:#ecfdf3!important;border:1px solid #9fd8b6!important;border-radius:8px!important;white-space:nowrap}
#quickBar .quick-payload button[data-action].pc-step-btn{flex-direction:row;gap:5px;min-height:34px;height:34px;align-self:center;padding:0 10px}
#quickBar .quick-payload button[data-action].pc-step-layout{margin-right:6px}
#quickBar .pc-step-btn .pc-lay-ico{width:16px;height:16px;flex:none;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linejoin:round}""")
R("""b.textContent=cols===2?'⇄ 배치(2열)':'⇄ 배치';""",
  """b.innerHTML=`<svg class="pc-lay-ico" viewBox="0 0 24 24" aria-hidden="true">${cols===2?'<rect x="3.5" y="4.5" width="7" height="15" rx="1.5"/><rect x="13.5" y="4.5" width="7" height="15" rx="1.5"/>':'<rect x="4" y="4" width="16" height="4.5" rx="1.3"/><rect x="4" y="10" width="16" height="4.5" rx="1.3"/><rect x="4" y="16" width="16" height="4" rx="1.3"/>'}</svg>${cols===2?'배치 · 2열':'배치'}`; /*pc-v12660 ⇄(좌우 바꾸기로 오해) → 칸 모양 그림*/""")
R("""hint.textContent='내용과 연결은 유지됩니다. 긴 글이 한 상자에도 들어가지 않으면 문장을 나누거나 글자 크기를 조정하세요. 변경은 실행 취소할 수 있습니다. 나중에 다시 고르려면: 항목 선택 → 간편편집바 [⇄ 배치].';""",
  """hint.innerHTML='내용과 연결은 유지됩니다.<br>긴 글이 한 상자에 들어가지 않으면 문장을 나누거나 글자 크기를 조정하세요.<br>변경은 실행 취소할 수 있습니다.<br>나중에 다시 고르려면: 항목 선택 → 간편편집바 [배치].';""")

# ── 9) 문장 배치: 앱 화면 글은 단어 단위, 슬라이드 본문은 그대로 · 흐름도 안내 번호 ──
R("""html,body{margin:0;height:100%;color:var(--ink);background:var(--ui)}""",
  """html,body{margin:0;height:100%;color:var(--ink);background:var(--ui);word-break:keep-all;overflow-wrap:break-word}""")
R(""".rv-stage{position:relative;width:1120px;height:790px;overflow:hidden;isolation:isolate;transform-origin:top left;color:#1b3046}""",
  """.rv-stage{position:relative;width:1120px;height:790px;overflow:hidden;isolation:isolate;transform-origin:top left;color:#1b3046;word-break:normal;overflow-wrap:normal}""")
R("""let body='<p class="inspector-tip rv-flow-tip">① 흐름도를 클릭해 전체 선택 → ② 단계를 한 번 더 클릭해 개별 선택 → 더블클릭으로 글자 수정 · 끌어서 위치 조정. 연결선은 자동으로 따라갑니다.</p>';""",
  """let body='<ol class="pc-steps rv-flow-tip"><li>흐름도를 클릭 → 전체 선택</li><li>단계를 한 번 더 클릭 → 그 단계만 선택</li><li>두 번 클릭 → 글자 고치기</li><li>끌기 → 자리 옮기기</li></ol><p class="inspector-tip rv-flow-tip">연결선은 자동으로 따라갑니다.</p>';""")
R(""".rv-flow-panel .rv-flow-tip{margin:0 0 8px}""",
  """.rv-flow-panel .rv-flow-tip{margin:0 0 8px}
#inspector ol.pc-steps,.pc-paste-help ol.pc-steps{margin:0 0 8px;padding:0 0 0 22px;font-size:12px;line-height:1.55;color:#334155}
#inspector ol.pc-steps>li,.pc-paste-help ol.pc-steps>li{margin:2px 0;padding-left:2px}
#inspector ol.pc-steps>li::marker,.pc-paste-help ol.pc-steps>li::marker{font-weight:800;color:#2563EB}""")

# ── 10) 메뉴 전환 흐름 ────────────────────────────────────────────────
# 10-a 설정 칸: 그림자(이름표 뗀 옛 모습)도 칸 색·그림 유지 → [data-accordion=x] 규칙이 data-pc-was 에도 걸리게(제자리 수정)
pat = re.compile(r'\[data-accordion=("?)([\w-]+)\1\]')
for sid, least in (('rv-startup-no-editor-flash', 3), ('pc-ui-css', 15)):
    a = html.index(f'<style id="{sid}">'); b = html.index('</style>', a)
    css = html[a:b]
    n_all = len(re.findall(r'\[data-accordion', css)); css2, n = pat.subn(lambda m: f':is([data-accordion={m.group(1)}{m.group(2)}{m.group(1)}],[data-pc-was={m.group(1)}{m.group(2)}{m.group(1)}])', css)
    assert n == n_all and n >= least, (sid, n, n_all)
    html = html[:a] + css2 + html[b:]
R("""root.innerHTML=html;syncInspectorTabs();""", """pcInspBefore(root,false);root.innerHTML=html;syncInspectorTabs();""")
R("""if(deps.state.chooseTab(st,tab.dataset.inspectorTab,true)){syncInspectorTabs();$('#inspector').scrollTop=0;}""",
  """if(deps.state.chooseTab(st,tab.dataset.inspectorTab,true)){pcInspBefore($('#inspector'),true);syncInspectorTabs();$('#inspector').scrollTop=0;}""")
R(""" for(const el of [...root.children]){
  const accordion=el.dataset.accordion;""", """ for(const el of [...root.children]){
  if(el.hasAttribute('data-pc-ghost'))continue;
  const accordion=el.dataset.accordion;""")
R("""
function syncRibbon(){const o=obj();""", """
/*pc-v12660 설정 칸 전환: 다른 개체·탭으로 내용이 통째로 바뀌면 흐름 있게(움직임 줄이기 설정이면 바로).
 탭이 바뀜 → 탭 바탕처럼 옆으로 미끄러짐(옛 모습은 반대쪽으로 빠지며 흐려짐).
 같은 탭에서 칸이 생기거나 없어짐 → 칸 펼침·접힘처럼 높이가 늘고 줆.
 옛 모습 = 이름표(id·data-prop·data-action·data-accordion)를 뗀 그림자: 눌리지 않고 찾기에 안 걸림, 0.18초 뒤 사라짐*/
const PC_INSP_MS=180,PC_INSP_EASE='cubic-bezier(.2,.8,.2,1)',PC_INSP_TABS=['object','layers','page'];
let pcInspKey='',pcInspFx=null,pcInspPend=null,pcInspTimer=0;
function pcInspCtx(){return (st.inspectorTab||'page')+'|'+[...st.selected].sort().join(',');}
function pcInspMotion(root){return !!document.body.animate&&root.clientHeight>0&&!matchMedia('(prefers-reduced-motion: reduce)').matches;}
function pcInspGhosts(root){return [...root.children].filter(e=>e.hasAttribute('data-pc-ghost'));}
function pcInspStrip(n){
 for(const x of [n,...n.querySelectorAll('[id],[data-prop],[data-action],[data-accordion],[name],[for]')]){
  if(x.dataset.accordion){x.dataset.pcWas=x.dataset.accordion;delete x.dataset.accordion;}
  for(const k of ['id','data-prop','data-action','name','for'])x.removeAttribute(k);
 }
 n.setAttribute('data-pc-ghost','');n.setAttribute('aria-hidden','true');n.inert=true;return n;
}
function pcInspBefore(root,live){ // 바뀌기 직전 모습 기억(한 순간 여러 번 그려도 한 번만) · live: 노드가 그대로 남는 탭 단추 → 본뜸
 if(pcInspPend||!root)return;
 const key=pcInspCtx(),changed=!!pcInspKey&&key!==pcInspKey&&pcInspMotion(root);pcInspKey=key;
 const ghosts=pcInspGhosts(root);if(!changed&&!ghosts.length&&!pcInspFx)return;
 ghosts.forEach(g=>g.remove());
 const p=pcInspPend={changed,ghosts:changed?[]:ghosts,tab:root.dataset.panel||''};
 if(changed){const r=root.getBoundingClientRect();
  p.top=root.scrollTop;p.rect=[r.left+root.clientLeft,r.top+root.clientTop,root.clientWidth,root.clientHeight];p.pad=getComputedStyle(root).padding;
  p.nodes=[...root.children].filter(e=>!e.hidden).map(e=>({id:e.dataset.accordion||'',el:live?e.cloneNode(true):e,h:e.offsetHeight,mb:getComputedStyle(e).marginBottom}));}
 queueMicrotask(()=>{pcInspPend=null;pcInspAfter(root,p);});
}
function pcInspPut(root,g){ // 없어진 칸 그림자는 원래 자리에서 접힘
 const order=g._pcOrder||[],at=order.indexOf(g._pcId);
 root.insertBefore(g,[...root.children].find(e=>!e.hasAttribute('data-pc-ghost')&&order.indexOf(e.dataset.accordion)>at)||null);
}
function pcInspAfter(root,p){
 if(!root.isConnected)return;
 if(p.changed){pcInspClear(root);const tab=root.dataset.panel||'',now=performance.now();
  if(p.tab&&p.tab!==tab){
   const g=document.createElement('div'),inner=document.createElement('div'),[l,t,w,h]=p.rect;g.className='pc-insp-ghost';inner.className='pc-insp-ghost-in';
   Object.assign(g.style,{left:l+'px',top:t+'px',width:w+'px',height:h+'px'});inner.style.padding=p.pad;inner.style.transform=`translateY(${-p.top}px)`;
   for(const n of p.nodes)inner.append(n.el);g.append(inner);root.append(pcInspStrip(g));
   pcInspFx={kind:'slide',t0:now,dir:Math.sign(PC_INSP_TABS.indexOf(tab)-PC_INSP_TABS.indexOf(p.tab))||1};
  }else{
   const ids=new Set([...root.children].filter(e=>!e.hidden&&e.dataset.accordion).map(e=>e.dataset.accordion)),old=p.nodes.filter(n=>n.id),order=old.map(n=>n.id);
   const added=[...ids].filter(id=>!order.includes(id));
   const gone=old.filter(n=>!ids.has(n.id)).map(n=>Object.assign(pcInspStrip(n.el),{_pcH:n.h,_pcMb:n.mb,_pcOrder:order,_pcId:n.id}));
   pcInspFx=added.length||gone.length?{kind:'sec',t0:now,added}:null;for(const g of gone)pcInspPut(root,g);
  }
 }else for(const g of p.ghosts){if(g.classList.contains('pc-insp-ghost'))root.append(g);else if(!root.querySelector(`:scope>[data-accordion="${CSS.escape(g._pcId||'')}"]`))pcInspPut(root,g);}
 pcInspPlay(root);
}
function pcInspRun(el,kf,t){for(const a of el.getAnimations())if(a.id==='pcInsp')a.cancel();const a=el.animate(kf,{duration:PC_INSP_MS,delay:-t,easing:PC_INSP_EASE});a.id='pcInsp';return a;}
function pcInspPlay(root){
 const fx=pcInspFx;if(!fx)return;const t=performance.now()-fx.t0;if(t>=PC_INSP_MS){pcInspClear(root);return;}
 clearTimeout(pcInspTimer);pcInspTimer=setTimeout(()=>pcInspClear(root),PC_INSP_MS-t+30);
 if(fx.kind==='slide'){const d=fx.dir*22;
  for(const e of root.children){if(e.hidden)continue;
   if(e.classList.contains('pc-insp-ghost'))pcInspRun(e,[{transform:'none',opacity:1},{transform:`translateX(${-d}px)`,opacity:0}],t);
   else pcInspRun(e,[{transform:`translateX(${d}px)`,opacity:0},{transform:'none',opacity:1}],t);}
 }else{
  for(const id of fx.added){const e=root.querySelector(`:scope>[data-accordion="${CSS.escape(id)}"]`);if(!e||e.hidden)continue;
   const h=e.offsetHeight,mb=getComputedStyle(e).marginBottom;e.style.overflow='clip';
   pcInspRun(e,[{height:'0px',opacity:0,marginBottom:'0px'},{height:h+'px',opacity:1,marginBottom:mb}],t);}
  for(const g of pcInspGhosts(root)){if(g._pcH==null)continue;g.style.overflow='clip';
   pcInspRun(g,[{height:g._pcH+'px',opacity:1,marginBottom:g._pcMb},{height:'0px',opacity:0,marginBottom:'0px'}],t);}
 }
}
function pcInspClear(root){clearTimeout(pcInspTimer);pcInspFx=null;pcInspGhosts(root).forEach(g=>g.remove());
 for(const e of root.children)if(e.style.overflow==='clip')e.style.overflow='';}
function syncRibbon(){const o=obj();""")
# 10-b 간편바 · 고르기 창 · 설명 창: 나타남(살짝 떠오름)·사라짐(흐려짐). 숨김 순간부터 손 뗌(pointer-events)
R(""".quick-bar{position:fixed;z-index:9500;display:flex;gap:3px;background:white;border:1px solid #d2e1ef;border-radius:11px;padding:5px;box-shadow:0 9px 30px #0f2c4640;transition:opacity .15s,transform .15s;}""",
  """.quick-bar{position:fixed;z-index:9500;display:flex;gap:3px;background:white;border:1px solid #d2e1ef;border-radius:11px;padding:5px;box-shadow:0 9px 30px #0f2c4640;transition:opacity .14s ease-out,transform .14s ease-out,display .14s allow-discrete;}
.quick-bar[hidden]{opacity:0;transform:translateY(3px);pointer-events:none}
@starting-style{.quick-bar:not([hidden]){opacity:.4;transform:translateY(4px)}}""")
R(""".placement-picker[hidden]{display:none}""",
  """.placement-picker[hidden]{display:none;opacity:0;transform:translateY(3px);pointer-events:none;transition:opacity .12s ease-in,transform .12s ease-in,display .12s allow-discrete}
.placement-picker.pc-pick-chart{width:380px}""")
R(""".rv-chart-paste textarea{""", """.pc-paste-help{position:fixed;z-index:12020;width:304px;box-sizing:border-box;padding:12px 14px;background:#fff;border:1px solid #d4e3f0;border-radius:14px;box-shadow:0 16px 42px #122b4e37;font-size:12px;color:#1e293b;transition:opacity .14s ease-out,transform .14s ease-out,display .14s allow-discrete}
.pc-paste-help[hidden]{display:none;opacity:0;transform:translateY(3px);pointer-events:none}
@starting-style{.pc-paste-help:not([hidden]){opacity:.4;transform:translateY(4px)}}
.pc-paste-help .pc-ph-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;font-size:13px;color:#0f172a}
.pc-paste-help .pc-ph-x{border:0;background:transparent;color:#64748b;font-size:14px;cursor:pointer;padding:2px 6px;border-radius:6px}
.pc-paste-help kbd{display:inline-block;padding:0 4px;border:1px solid #cbd5e1;border-bottom-width:2px;border-radius:4px;background:#f8fafc;font:700 11px/1.4 inherit}
.pc-paste-help .pc-ph-ex{border-collapse:collapse;margin:4px 0 8px 22px;font-size:11px}
.pc-paste-help .pc-ph-ex th,.pc-paste-help .pc-ph-ex td{border:1px solid #cbd5e1;padding:2px 8px;text-align:center}
.pc-paste-help .pc-ph-ex tr:first-child th{background:#eff6ff;color:#1d4ed8}
.pc-paste-help .pc-ph-ex td{font-variant-numeric:tabular-nums}
.pc-paste-help .pc-ph-rules{margin:0 0 10px;padding-left:18px;color:#475569;line-height:1.55}
.pc-paste-help .pc-ph-act{display:flex;justify-content:flex-end;gap:6px}
.pc-paste-help .pc-ph-act button{border:1px solid #b8cbdc;color:#214b67;background:#eff7ff;border-radius:7px;min-height:30px;padding:4px 10px;font-weight:700;cursor:pointer}
.rv-chart-paste textarea{""")
R("""function hideMenus(){ $('#insertPicker').hidden=true;$('#rightMenu').hidden=true;}""",
  """function hideMenus(){ $('#insertPicker').hidden=true;$('#rightMenu').hidden=true;const ph=$('#pcPasteHelp');if(ph)ph.hidden=true;}""")
# 그래프 고르기 창 그림·구역 제목
R(""".placement-choices .shape-preview.rounded{border-radius:12px}""",
  """.placement-choices .shape-preview.rounded{border-radius:12px}
.placement-choices .pc-pick-cap{flex:0 0 100%;margin:4px 0 -2px;font-size:11px;font-weight:800;color:#5b7489;letter-spacing:.02em}
.placement-choices .pc-pick-cap:first-child{margin-top:0}
.placement-choices .pc-chart-pv{width:48px;height:32px;flex:none}
.placement-choices .pc-chart-pv svg{width:100%;height:100%;display:block;overflow:visible}""")
# 간편바 내용이 통째로 바뀔 때(다른 개체로 옮김) 짧게 이어 붙임 — 자리·크기는 그대로, 바로 클릭 가능
R("""/*pc-v12660 그래프 간편바 [📋 붙여넣기]""", """let pcQbKey=''; /*pc-v12660 간편바: 다른 개체로 옮기면 내용이 0.14초 흐림→또렷(바로 클릭 가능)*/
EXT.on('afterQuickBar',()=>{const bar=$('#quickBar');if(!bar||bar.hidden||st.drag){if(bar?.hidden)pcQbKey='';return;}
 const k=[...st.selected].sort().join(','),was=pcQbKey;if(k===was)return;pcQbKey=k;
 if(!was||!bar.animate||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 for(const a of bar.getAnimations())if(a.id==='pcQb')a.cancel();const a=bar.querySelector('.quick-payload')?.animate([{opacity:.45},{opacity:1}],{duration:140,easing:'ease-out'});if(a)a.id='pcQb';});
/*pc-v12660 그래프 간편바 [📋 붙여넣기]""")
# 설정 칸 그림자 틀
R("""#inspector{min-height:0;scrollbar-gutter:stable;}""",
  """#inspector{min-height:0;scrollbar-gutter:stable;}
#inspector>.pc-insp-ghost{position:fixed;z-index:5;overflow:hidden;pointer-events:none;box-sizing:border-box;margin:0}
#inspector>.pc-insp-ghost>.pc-insp-ghost-in{box-sizing:border-box}""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.65.0 · 편집 막대 본문 가림 수정 · 작은 화면 좌우 패널 접기';", "const BUILD_VERSION='PageCraft v12.66.0 · 메뉴 전환 흐름·지움 복원 고정·배경 그라데이션·그래프 그림 고르기·Enter 줄바꿈·간편바 정리';")
R('Jungmin Jo · PageCraft v12.65.0</span>', 'Jungmin Jo · PageCraft v12.66.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
