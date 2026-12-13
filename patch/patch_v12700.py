"""PageCraft v12.70.0 — 사용법 메뉴·앱 안 설명서·글상자 단추·빈 페이지 시작 안내·임시저장 바로 복구·새 문서 양식
기준: v12.69.0 Lite.
 1) '? 사용법' 한 단추 → 작은 메뉴 3개(#26 드롭다운):
    ① 화면 따라 하기(기존 14단계 안내) ② 분야별 설명서(14장, #34 모달·#37 탭 전환·안쪽 검색) ③ 단축키 모아 보기(PC_KEYMAP 기반)
    + 상세 설정 '찾기'(#pcFindInput)가 설명서 14장·단축키도 함께 검색해 바로 해당 장으로 이동
 2) 글상자 넣는 단추(위 도구줄 [글상자], data-action=insertText) + 설정 찾기 항목
    (1366·1440·1536 폭에서 위 도구줄 1줄 유지하도록 테마 칸·여백 미세 조정)
 3) 빈 페이지 안내 때 위 도구줄 시작 단추(글상자·도형·그래프·표·미디어) 살짝 빛남(pc-empty-hint, 동작 줄이기 설정 시 고정 강조)
 4) 다시 열 때 임시저장본이 현재 HTML보다 새로우면 바로 복구 묻기(HTML 저장 시 #revival-project data-pc-saved-at 기록 — 저장 JSON 불변)
 5) 새 문서 → 확인 후 바로 양식 고르기 창(여러 장 골라 시작, 취소하면 빈 페이지 유지)
Usage: python3 -I patch/patch_v12700.py <PageCraft_v12.69.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.69.0 · 사용법 안내: 굵게·회전 손잡이·실제 예시 양식·마우스 동선·엑셀 설명 자리·영상 애니메이션'" in html, 'needs v12.69.0'
assert 'pc-v12700' not in html, 'already patched'

# ── 1) CSS (<style id="pc-ui-css"> 안 해당 구역 직접 수정, !important 0개) ──
# 1-a) ? 사용법 메뉴(#26 드롭다운) · 분야별 설명서(#34 모달 · #37 탭 전환) · 빈 페이지 도구줄 빛남
R(""".header-actions .rv-guide-btn.pc-pulse{animation:pc-pulse 1.1s ease-out 3}
@media(prefers-reduced-motion:reduce){.header-actions .rv-guide-btn.pc-pulse{animation:none;outline:3px solid #FCD34D}}""",
  """.header-actions .rv-guide-btn.pc-pulse{animation:pc-pulse 1.1s ease-out 3}
/* #26 드롭다운: ? 사용법 메뉴 · #34 모달: 분야별 설명서(14장) · 빈 페이지 시작 단추 빛남 */
.pc-help-menu{position:relative;display:inline-flex}
.pc-help-menu .rv-guide-btn .pc-help-caret{margin-left:2px;font-size:10px;opacity:.8}
.pc-help-panel{position:absolute;top:calc(100% + 6px);right:0;z-index:9700;min-width:258px;padding:6px;background:#fff;border:1px solid #D5DEEA;border-radius:12px;box-shadow:0 14px 36px rgba(15,23,42,.18);display:flex;flex-direction:column;gap:2px;transition:opacity .12s ease-out,transform .12s ease-out,display .12s allow-discrete}
.pc-help-panel[hidden]{display:none;opacity:0;transform:translateY(-4px);pointer-events:none}
@starting-style{.pc-help-panel:not([hidden]){opacity:.35;transform:translateY(-4px)}}
.pc-manual-dlg{width:min(940px,94vw);height:min(680px,88vh);max-width:94vw;max-height:88vh;padding:0;border:1px solid #CFDCE8;border-radius:16px;background:#fff;color:#172B42;box-shadow:0 24px 64px rgba(15,23,42,.28);overflow:hidden}
.pc-manual-dlg[open]{display:flex;flex-direction:column}
.pc-manual-dlg::backdrop{background:rgba(13,29,47,.48)}
.pc-manual-head{position:relative;flex:0 0 auto;display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:14px 52px 14px 20px;border-bottom:1px solid #E5ECF3;background:#F8FAFC}
.pc-manual-head>.pc-x{top:16px;right:14px}
.pc-manual-title{display:flex;align-items:center;gap:8px;margin:0;font-size:17px;font-weight:800;color:#0F172A;white-space:nowrap}
.pc-manual-ver{padding:2px 7px;border-radius:999px;background:#DBEAFE;color:#1D4ED8;font-size:11px;font-weight:700}
.pc-manual-tools{display:flex;align-items:center;gap:8px;margin-left:auto;flex:1 1 260px;justify-content:flex-end;min-width:0}
.pc-manual-search{flex:1 1 200px;max-width:300px;min-width:140px;height:34px;padding:0 11px;border:1px solid #CBD5E1;border-radius:9px;background:#fff;color:#0F172A;font:500 13px/1 inherit}
.pc-manual-search:focus{outline:none;border-color:#2563EB;box-shadow:0 0 0 3px #BFDBFE}
.pc-manual-tour-btn{flex:none;height:34px;padding:0 11px;border:1px solid #F59E0B;border-radius:9px;background:#FEF3C7;color:#78350F;font:700 12.5px/1 inherit;cursor:pointer;white-space:nowrap}
.pc-manual-tour-btn:hover{background:#FDE68A}
.pc-manual-body{flex:1 1 auto;min-height:0;display:grid;grid-template-columns:214px minmax(0,1fr)}
.pc-manual-nav{overflow-y:auto;padding:10px 8px;border-right:1px solid #E5ECF3;background:#F8FAFD;display:flex;flex-direction:column;gap:2px}
.pc-manual-nav button{display:flex;align-items:center;gap:7px;width:100%;padding:8px 10px;border:0;border-left:3px solid transparent;border-radius:8px;background:transparent;color:#334155;font:600 12.5px/1.35 inherit;text-align:left;cursor:pointer;word-break:keep-all;transition:background .14s ease,color .14s ease,border-color .14s ease}
.pc-manual-nav button:hover{background:#EEF4FF;color:#0F172A}
.pc-manual-nav button[aria-selected="true"]{background:#E0EEFF;border-left-color:#1D4ED8;color:#1E3A8A;font-weight:800}
.pc-manual-nav .pc-mn-num{flex:none;width:18px;font-size:11px;font-weight:800;color:#64748B;text-align:right;font-variant-numeric:tabular-nums}
.pc-manual-nav button[aria-selected="true"] .pc-mn-num{color:#1D4ED8}
.pc-manual-pane{overflow-y:auto;padding:20px 24px 28px;font-size:13.5px;line-height:1.68;color:#1E293B;word-break:keep-all}
.pc-manual-pane h3{margin:0 0 12px;font-size:18px;font-weight:800;color:#0F172A;display:flex;align-items:center;gap:8px}
.pc-manual-pane h4{margin:16px 0 6px;font-size:13.5px;font-weight:800;color:#1D4ED8}
.pc-manual-pane p{margin:0 0 10px}
.pc-manual-pane ol,.pc-manual-pane ul{margin:0 0 12px;padding-left:22px}
.pc-manual-pane li{margin:4px 0}
.pc-manual-pane ol>li::marker{font-weight:800;color:#2563EB}
.pc-manual-pane table{width:100%;border-collapse:collapse;margin:8px 0 14px;font-size:12.5px;line-height:1.5}
.pc-manual-pane th,.pc-manual-pane td{border:1px solid #DCE4EE;padding:7px 10px;text-align:left;vertical-align:top}
.pc-manual-pane th{background:#F1F5F9;color:#0F172A;font-weight:700;white-space:nowrap}
.pc-manual-pane tbody th{background:#F8FAFC;font-weight:600;white-space:normal}
.pc-manual-pane table.pc-keys-tbl th:first-child{width:31%}
.pc-manual-pane table.pc-keys-tbl td:nth-child(2){width:22%;color:#334155}
.pc-manual-pane kbd{display:inline-block;margin:1px 0;padding:1px 6px;border:1px solid #CBD5E1;border-bottom-width:2px;border-radius:5px;background:#F8FAFC;color:#0F172A;font:700 11.5px/1.45 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:normal}
.pc-manual-pane mark{padding:0 2px;border-radius:3px;background:#FEF08A;color:#0F172A}
.pc-manual-note{margin:10px 0;padding:10px 12px;border:1px solid #DBEAFE;border-radius:10px;background:#EFF6FF;color:#1E3A8A;font-size:12.5px}
.pc-manual-hits{display:flex;flex-direction:column;gap:8px}
.pc-manual-hit{display:flex;flex-direction:column;align-items:flex-start;gap:3px;width:100%;padding:10px 12px;border:1px solid #DCE4EE;border-radius:10px;background:#fff;color:#1E293B;text-align:left;cursor:pointer;font:inherit}
.pc-manual-hit:hover{border-color:#93C5FD;background:#F0F7FF}
.pc-manual-hit b{font-size:13.5px;color:#1D4ED8}
.pc-manual-hit span{font-size:12.5px;color:#475569;line-height:1.5}
.pc-manual-empty{padding:24px 12px;text-align:center;color:#64748B;font-size:13px}
@media(max-width:1100px){.pc-manual-body{grid-template-columns:172px minmax(0,1fr)}.pc-manual-pane{padding:16px 18px 22px}}
@media(max-height:660px){.pc-manual-dlg{height:min(92vh,560px);max-height:92vh}.pc-manual-head{padding:10px 48px 10px 16px}.pc-manual-head>.pc-x{top:12px;right:12px}.pc-manual-nav{padding:6px}.pc-manual-nav button{padding:6px 8px;font-size:12px}.pc-manual-pane{padding:14px 18px 20px;font-size:13px}}
@keyframes pc-empty-glow{0%,100%{box-shadow:0 0 0 0 rgba(37,99,235,0);background:#EFF6FF;border-color:#93C5FD}50%{box-shadow:0 0 0 4px rgba(37,99,235,.22);background:#DBEAFE;border-color:#60A5FA}}
.ribbon.pc-empty-hint :is([data-action=insertText],[data-action=insert],[data-action=insertChart],[data-action=insertTable],[data-action=media]){background:#EFF6FF;border-color:#93C5FD;animation:pc-empty-glow 2.2s ease-in-out infinite}
.ribbon.pc-empty-hint :is([data-action=insertText],[data-action=insert],[data-action=insertChart],[data-action=insertTable],[data-action=media]):hover{animation:none;background:#DBEAFE;border-color:#3B82F6}
@media(prefers-reduced-motion:reduce){.header-actions .rv-guide-btn.pc-pulse{animation:none;outline:3px solid #FCD34D}.pc-help-panel{transition:none}.ribbon.pc-empty-hint .tool-btn{animation:none}}""")

# 1-b) 위 도구줄 1줄 유지(1366·1440·1536): 글상자 단추 1개 추가에 맞춰 좁은 폭 테마 칸·여백 미세 조정
R("""@media(max-width:1599px){#app .ribbon select#themeSelect{min-width:150px;max-width:150px}}@media(max-width:1439px){""",
  """@media(max-width:1599px){#app .ribbon select#themeSelect{min-width:136px;max-width:136px}}@media(max-width:1439px){#app .ribbon select#themeSelect{min-width:116px;max-width:116px}#app .ribbon .tool-btn{padding-left:6px;padding-right:6px}""")

# ── 2) 글상자 단추 + 빈 페이지 시작 안내 ────────────────────
R('<button class="tool-btn" data-action="insert">▢ <small>도형·콘텐츠</small></button>',
  '<button class="tool-btn" data-action="insertText" title="글상자 넣기 — 클릭하거나 드래그해서 배치">T <small>글상자</small></button><button class="tool-btn" data-action="insert">▢ <small>도형·콘텐츠</small></button>')
R('<div class="stage-empty-help" hidden="" id="stageEmptyHelp">빈 페이지입니다. 도형·콘텐츠를 추가하세요.</div>',
  '<div class="stage-empty-help" hidden="" id="stageEmptyHelp">빈 페이지입니다. 위 도구줄에서 글상자·도형·그래프·표·미디어를 추가하세요.</div>')
R(""" insert:'<rect x="3.5" y="12" width="8" height="8" rx="1.5"/><circle cx="16" cy="8" r="4.5"/>',""",
  """ insertText:'<rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M8.5 9.5h7M12 9.5v6"/>',
 insert:'<rect x="3.5" y="12" width="8" height="8" rx="1.5"/><circle cx="16" cy="8" r="4.5"/>',""")
R("""case 'insert':showPlacement('shape',event.target);break;""",
  """case 'insertText':beginPlacement('text');break;case 'insert':showPlacement('shape',event.target);break;""")
R("""$('#placementHint').textContent=kind==='line'&&opts.lineArrow?'화살표 그리기: 시작점에서 끝점까지 끄세요 · Shift 45° 단위 · 클릭만 하면 기본 크기 · Esc 취소':`${M.TYPE_LABEL[kind]} 배치: 화면을 클릭하거나 드래그하세요 · Esc 취소`; /*pc-v12680*/
 hideMenus();""",
  """$('#placementHint').textContent=kind==='line'&&opts.lineArrow?'화살표 그리기: 시작점에서 끝점까지 끄세요 · Shift 45° 단위 · 클릭만 하면 기본 크기 · Esc 취소':kind==='text'?'글상자 배치: 놓을 자리를 클릭하거나 드래그하세요 · Esc 취소':`${M.TYPE_LABEL[kind]} 배치: 화면을 클릭하거나 드래그하세요 · Esc 취소`; /*pc-v12700*/
 $('.ribbon')?.classList.remove('pc-empty-hint');
 hideMenus();""")
R("""function cancelPlacement(){st.placement=null;st.placeStart=null;$('#placementPicker').hidden=true;$('#placementHint').hidden=true;$('#stageViewport').classList.remove('placing');}""",
  """function cancelPlacement(){st.placement=null;st.placeStart=null;$('#placementPicker').hidden=true;$('#placementHint').hidden=true;$('#stageViewport').classList.remove('placing');$('.ribbon')?.classList.toggle('pc-empty-hint',!current()?.objects?.length);}""")
R("""const {kind}=pending,base=kind==='line'?[360,32]:kind==='audio'?[350,92]:kind==='flow'?[520,560]:['table','chart'].includes(kind)?[670,330]:kind==='shape'?[300,175]:[370,245];""",
  """const {kind}=pending,base=kind==='line'?[360,32]:kind==='audio'?[350,92]:kind==='flow'?[520,560]:['table','chart'].includes(kind)?[670,330]:kind==='shape'?[300,175]:kind==='text'?[360,96]:[370,245];""")
R("""$('#stageEmptyHelp').hidden=!!p.objects.length;markSelection();updateQuickBar();""",
  """$('#stageEmptyHelp').hidden=!!p.objects.length;$('.ribbon')?.classList.toggle('pc-empty-hint',!p.objects.length&&!st.placement);markSelection();updateQuickBar();""")

# ── 3) 새 문서 → 양식 고르기 창 바로 ───────────────────────
R("""case 'new':{if(confirm('새 프로젝트를 시작하시겠습니까? 현재 작업은 자료 저장 또는 HTML 저장으로 별도 보관할 수 있습니다.')){
  const project=M.createProject(CATALOG,PALETTES,'');
  const emptyPage=M.createPage(CATALOG[0],PALETTES[0],0);
  project.pages=[emptyPage];project.currentPageId=emptyPage.id;project.title='새 프레젠테이션';
  replaceProject(project);
 }break;}""",
  """case 'new':{if(confirm('새 프로젝트를 시작하시겠습니까? 현재 작업은 자료 저장 또는 HTML 저장으로 별도 보관할 수 있습니다.')){
  const project=M.createProject(CATALOG,PALETTES,'');
  const emptyPage=M.createPage(CATALOG[0],PALETTES[0],0);
  project.pages=[emptyPage];project.currentPageId=emptyPage.id;project.title='새 프레젠테이션';
  replaceProject(project);chooseTemplates('new'); /*pc-v12700 새 문서 → 양식 고르기 창 바로*/
 }break;}""")
R("""$('#templateDialogTitle').textContent=mode==='add'?'여러 양식을 선택하여 페이지 추가':'현재 페이지 양식 변경';""",
  """$('#templateDialogTitle').textContent=mode==='add'?'여러 양식을 선택하여 페이지 추가':mode==='new'?'새 문서 — 시작할 양식 선택':'현재 페이지 양식 변경';""")
R("""$('#templateSelectedCount').textContent=st.dialogMode==='add'?`${st.pendingTemplates.length}장 선택`:`${st.pendingTemplates.length?'양식 1종 선택':'선택 없음'}`;
 $('#confirmTemplate').disabled=!st.pendingTemplates.length;
 $('#confirmTemplate').textContent=st.dialogMode==='add'?`선택한 ${st.pendingTemplates.length}장 추가`:'양식 변경';""",
  """$('#templateSelectedCount').textContent=st.dialogMode==='change'?`${st.pendingTemplates.length?'양식 1종 선택':'선택 없음'}`:`${st.pendingTemplates.length}장 선택`;
 $('#confirmTemplate').disabled=!st.pendingTemplates.length;
 $('#confirmTemplate').textContent=st.dialogMode==='add'?`선택한 ${st.pendingTemplates.length}장 추가`:st.dialogMode==='new'?`선택한 ${st.pendingTemplates.length}장으로 시작`:'양식 변경';""")
R("""  if(st.dialogMode==='add'){
   let firstAddedPageId=null;
   for(const id of ids){const t=CATALOG.find(t=>t.id===id),page=M.createPage(t,PALETTES.find(x=>x.id===(!st.templatePreviewThemeManual&&t.recommendedThemeId?t.recommendedThemeId:(st.templatePreviewThemeId||old.themeId)))||PALETTES[0],st.project.pages.length);applyRecommendedFonts(page);st.project.pages.push(page);if(!firstAddedPageId)firstAddedPageId=page.id;}
   if(firstAddedPageId)st.project.currentPageId=firstAddedPageId;
  }else{""",
  """  if(st.dialogMode==='add'||st.dialogMode==='new'){
   const made=[];
   for(const id of ids){const t=CATALOG.find(t=>t.id===id),page=M.createPage(t,PALETTES.find(x=>x.id===(!st.templatePreviewThemeManual&&t.recommendedThemeId?t.recommendedThemeId:(st.templatePreviewThemeId||old.themeId)))||PALETTES[0],st.dialogMode==='new'?made.length:st.project.pages.length+made.length);applyRecommendedFonts(page);made.push(page);}
   if(made.length){if(st.dialogMode==='new')st.project.pages=made;else st.project.pages.push(...made);st.project.currentPageId=made[0].id;}
  }else{""")

# ── 4) 다시 열 때 임시저장본이 더 새로우면 바로 복구 묻기 ────
R("""projectNode.setAttribute('data-pc-saved','1');""",
  """projectNode.setAttribute('data-pc-saved','1');projectNode.setAttribute('data-pc-saved-at',String(Date.now()));""")
R("""doc.querySelector('#mapDialog')?.removeAttribute('open');""",
  """doc.querySelector('#mapDialog')?.removeAttribute('open');doc.querySelector('#pcManualDialog')?.remove();
  {const hp=doc.querySelector('#pcHelpPanel');if(hp)hp.hidden=true;doc.querySelector('#pcHelpMenu')?.classList.remove('is-open');doc.querySelector('#pcHelpMenu [data-action=showGuide]')?.setAttribute('aria-expanded','false');doc.querySelector('.ribbon')?.classList.remove('pc-empty-hint');}""")
R("""function showRecoveryPrompt(){""",
  """function pcMaybeAutoRecover(){ /*pc-v12700 다시 열 때 임시저장본이 더 새로우면 바로 복구 묻기*/
 const c=st.recoveryCandidate;if(!c||st.recoveryDecisionMade)return;
 if(!$('#presentation')?.hidden||document.querySelector('#recoveryPrompt,dialog[open]'))return;
 const savedAt=Number(document.getElementById('revival-project')?.dataset.pcSavedAt||0);
 if(!c.updatedAt||(savedAt&&c.updatedAt<=savedAt))return;
 showRecoveryPrompt();
}
function showRecoveryPrompt(){""")
R(""" keep.addEventListener('click',()=>{st.recoveryDecisionMade=true;st.recoveryCandidate=null;overlay.remove();status('현재 HTML 파일 원본으로 열었습니다. 브라우저 자동저장본은 유지됩니다.');});
 buttons.append(keep,restore);panel.append(title,explanation,labels,note,buttons);overlay.append(panel);document.body.append(overlay);keep.focus();""",
  """ const onRecKey=e=>{if(e.key==='Escape'&&overlay.isConnected){e.preventDefault();e.stopImmediatePropagation();keep.click();}}; /*pc-v12700 #34 모달 Esc 닫기(원본 유지·임시저장 보존)*/
 const rmRec=()=>{window.removeEventListener('keydown',onRecKey,true);overlay.remove();};
 restore.addEventListener('click',()=>window.removeEventListener('keydown',onRecKey,true),true);
 keep.addEventListener('click',()=>{st.recoveryDecisionMade=true;st.recoveryCandidate=null;rmRec();status('현재 HTML 파일 원본으로 열었습니다. 브라우저 자동저장본은 유지됩니다.');});
 window.addEventListener('keydown',onRecKey,true);
 buttons.append(keep,restore);panel.append(title,explanation,labels,note,buttons);overlay.append(panel);document.body.append(overlay);keep.focus();""")
R("""st.recoveryCandidate={project:candidate,assets:record.assets||{},updatedAt:record.updatedAt,source:'IndexedDB:'+key};
   status('이전 자동 임시저장본이 있습니다. 복구하려면 상단 임시저장 복구를 누르세요.');""",
  """st.recoveryCandidate={project:candidate,assets:record.assets||{},updatedAt:record.updatedAt,source:'IndexedDB:'+key};
   status('이전 자동 임시저장본이 있습니다. 복구하려면 상단 임시저장 복구를 누르세요.');pcMaybeAutoRecover();""")
R("""$('#presentation').hidden=true;st.presentId=null;st.presentHistory=[];renderAll();}""",
  """$('#presentation').hidden=true;st.presentId=null;st.presentHistory=[];renderAll();pcMaybeAutoRecover();}""")
R("""document.documentElement.classList.remove('rv-launching');
void readBigDraft();requestAnimationFrame(fitZoom);""",
  """document.documentElement.classList.remove('rv-launching');
pcMaybeAutoRecover();void readBigDraft();requestAnimationFrame(fitZoom);""")

# ── 5) '? 사용법' 작은 메뉴 3개 + 앱 안 분야별 설명서(14장) + 단축키 + 상세 설정 찾기 연동 ──
MANUAL_JS = r"""
/*pc-v12700 #26 드롭다운(? 사용법 메뉴 3개) · #34 모달 · #37 탭 전환(분야별 설명서 14장 + 단축키)*/
const PC_MANUAL=Object.freeze([
 {id:'start',num:1,title:'시작하기',kw:'처음 시작 열기 오프라인 발표 편집 길잡이 사용법 설명서',body:`
  <ol>
   <li><code>PageCraft_v&lt;버전&gt;_Lite.html</code> 파일을 엣지·크롬으로 엽니다.<br>인터넷 없이 오프라인에서 바로 동작합니다.</li>
   <li>처음 받은 파일은 편집 화면, 저장한 파일은 발표 첫 장으로 시작합니다.<br>발표 화면 위 <b>[편집]</b>을 누르면 편집 화면으로 이동합니다.</li>
   <li>오른쪽 위 <b>[? 사용법 ▾]</b> 메뉴에서 <b>화면 따라 하기(14단계)</b>·<b>분야별 설명서(14장)</b>·<b>단축키 모아 보기</b>를 언제든 열 수 있습니다.</li>
   <li>오른쪽 <b>상세 설정 › 찾기</b>에 궁금한 기능이나 낱말을 치면 설정 자리와 설명서 해당 장을 함께 찾아 줍니다.</li>
  </ol>`},
 {id:'layout',num:2,title:'화면 구성',kw:'머리줄 도구줄 페이지 목록 편집 칸 간편바 상세 설정 접기 찾기',body:`
  <table><thead><tr><th>자리</th><th>하는 일</th></tr></thead><tbody>
   <tr><th>머리줄</th><td>문서 제목 · ? 사용법 ▾ · 새 문서 · 불러오기 · 저장 ▾(HTML·PPT·PDF·복구) · 영상 확인 · 발표</td></tr>
   <tr><th>위 도구줄</th><td>실행 취소 · 양식 · 글상자·도형·그래프·표·미디어 · 지우개 · 테마 · 페이지 배경 · 잠금 · 연결</td></tr>
   <tr><th>왼쪽 페이지 목록</th><td>페이지 고르기 · 순서(↑↓, 끌기) · 복사 · 삭제 · [+ 추가]</td></tr>
   <tr><th>가운데 편집 칸</th><td>페이지를 보며 개체를 고르고 옮기고 고침</td></tr>
   <tr><th>간편바</th><td>고른 개체 바로 위·아래에 뜨는 작은 막대. 자주 쓰는 서식</td></tr>
   <tr><th>오른쪽 상세 설정</th><td>탭 3개: 선택 개체 · 겹침·순서 · 페이지 설정</td></tr>
  </tbody></table>
  <p>작은 화면에서는 편집 칸 위 양 끝 단추로 좌우 칸을 접어 편집 칸을 넓힐 수 있습니다(접은 상태는 이 PC에 기억).</p>
  <p>원하는 설정이 어디 있는지 모르면 오른쪽 <b>찾기</b> 칸에 낱말을 입력하세요.</p>`},
 {id:'pages',num:3,title:'페이지와 양식',kw:'새 문서 페이지 추가 양식 변경 61종 목차 타임라인 순환 장식선 숨기기',body:`
  <ol>
   <li><b>[새 문서]</b>: 확인 후 바로 양식 고르기 창이 열립니다.<br>원하는 양식을 여러 장 골라 시작하거나, 닫으면 빈 페이지로 시작합니다.</li>
   <li><b>[페이지 추가]</b>: 양식을 여러 개 골라 새 페이지로 한 번에 넣습니다.</li>
   <li><b>[양식 변경]</b>: 지금 페이지의 배치만 바꿉니다.<br>글·내용은 그대로 유지합니다.</li>
   <li>양식은 표지·목차·그래프·표·타임라인·순환 단계 등 61종입니다.</li>
   <li>목차·타임라인·순환 단계는 간편바 <b>＋/－</b>로 칸 수를 바꾸고, 배치 단추로 2열·1열을 고릅니다.</li>
   <li>장식선이 거슬리면 페이지 설정의 <b>'장식선 숨기기 (이 페이지)'</b>로 페이지마다 숨길 수 있습니다.</li>
  </ol>`},
 {id:'insert',num:4,title:'개체 넣기',kw:'글상자 텍스트 도형 사각형 원 화살표 그래프 흐름도 표 미디어 그림 사진 영상 음악 캡처 복사 붙여넣기 빈 페이지',body:`
  <table><thead><tr><th>단추</th><th>넣는 것</th></tr></thead><tbody>
   <tr><th>글상자</th><td>글상자를 클릭하거나 끌어 바로 배치·입력</td></tr>
   <tr><th>도형·콘텐츠</th><td>사각형·둥근 사각형·동그라미·오각형·육각형·선·화살표</td></tr>
   <tr><th>그래프·도식</th><td>막대·꺾은선·원형·가로 막대·누적 막대·막대+선·도넛·일정(간트), 업무 흐름도 4종</td></tr>
   <tr><th>표</th><td>크기를 골라 표 넣기(최대 15행 × 10열)</td></tr>
   <tr><th>미디어</th><td>사진·그림 · 영상 · 배경 음악</td></tr>
  </tbody></table>
  <ul>
   <li>빈 페이지일 때는 위 도구줄의 시작 단추(글상자·도형·그래프·표·미디어)가 살짝 빛나 바로 시작할 자리를 알려 줍니다.</li>
   <li>화살표는 시작점에서 끝점까지 끌어 그립니다(놓은 곳 = 화살촉). <kbd>Shift</kbd>를 누른 채 끌면 0·45·90°로 맞춥니다.</li>
   <li>그림은 파일·끌어 놓기·<kbd>Ctrl+V</kbd>(캡처 그림) 모두 지원합니다. 긴 변이 2560px를 넘으면 자동으로 줄입니다.</li>
   <li>바깥에서 복사한 글을 빈 곳에 <kbd>Ctrl+V</kbd> 하면 새 글상자가 되고, 엑셀 칸을 붙여넣으면 새 표가 됩니다.</li>
  </ul>`},
 {id:'move',num:5,title:'고르기·옮기기·크기',kw:'선택 다중 선택 Shift 끌어 고르기 방향키 손잡이 회전 비율 고정 잠금 그룹 묶기 앞뒤 순서',body:`
  <ol>
   <li>개체를 누르면 고릅니다. <kbd>Shift</kbd>+누르기로 여러 개를 함께 고를 수 있습니다.</li>
   <li>빈 곳에서 끌면 사각형 안에 다 들어간 개체를 고릅니다(<kbd>Shift</kbd>·<kbd>Ctrl</kbd> 더하기, <kbd>Esc</kbd> 취소).</li>
   <li>방향키는 1px 이동, <kbd>Shift</kbd>+방향키는 10px 이동합니다.</li>
   <li>모서리 손잡이를 끌면 크기를 바꾸고, 아래 동그란 회전 손잡이로 돌립니다.<br><kbd>Shift</kbd>+모서리 끌기: 도형·그림은 비율 그대로, 선은 곧게·45°로 맞춥니다.</li>
   <li>잠긴 개체는 끌어도 움직이지 않고 안내가 뜹니다. 위 도구줄 <b>[배치 잠금]</b>(숫자 = 잠긴 개수)에서 한꺼번에 풀거나 잠급니다.</li>
   <li>묶기(<kbd>Ctrl+G</kbd>)·풀기(<kbd>Ctrl+Shift+G</kbd>), 앞뒤 순서(<kbd>Ctrl+]</kbd>·<kbd>Ctrl+[</kbd>)는 <b>겹침·순서</b> 탭에서도 합니다.</li>
  </ol>`},
 {id:'text',num:6,title:'글 고치기',kw:'글상자 편집 굵게 밑줄 맞춤 정렬 기호 특수문자 글씨색 그라데이션 글꼴 폰트 추가 관리',body:`
  <ol>
   <li>글상자·도형을 두 번 누르면 글 편집으로 들어갑니다.<br><kbd>Ctrl+Enter</kbd> 또는 <kbd>Esc</kbd>로 편집을 마치고 저장합니다.</li>
   <li>간편바에서 글자 크기·굵게·밑줄·맞춤(왼쪽·가운데·오른쪽)·기호·글씨색·그라데이션을 바꿉니다.</li>
   <li>글자 일부만 선택해 굵게·밑줄·색·크기·그라데이션을 줄 수 있습니다.</li>
   <li>글꼴 목록의 <b>'글꼴 추가 · 관리'</b>로 내 PC 글꼴을 문서 안에 넣으면 다른 PC에서도 똑같이 보입니다.</li>
  </ol>`},
 {id:'table',num:7,title:'표',kw:'표 셀 칸 선택 맞춤 높이 자동 줄바꿈 행 열 병합 테두리 엑셀 붙여넣기 Tab Enter F2',body:`
  <ol>
   <li>칸을 누르면 고릅니다. <kbd>Shift</kbd>+누르기로 여러 칸, <kbd>Tab</kbd> / <kbd>Shift+Tab</kbd>으로 다음·이전 칸으로 이동합니다.</li>
   <li>두 번 누르기·<kbd>Enter</kbd>·<kbd>F2</kbd>로 칸 글 편집을 시작합니다.<br>편집 중 <kbd>Enter</kbd>는 칸 안 줄바꿈, <kbd>Ctrl+Enter</kbd>·<kbd>Esc</kbd>는 편집 끝입니다.</li>
   <li><b>칸 글자 맞춤</b>: 상세 설정 › 표 전용 편집에서 가로·세로 맞춤을 고릅니다.<br>간편바 맞춤 단추와 <kbd>Ctrl+L</kbd>·<kbd>E</kbd>·<kbd>R</kbd>도 고른 칸에 적용됩니다.</li>
   <li><b>표 높이 자동</b>: 칸 글이 늘면 다른 줄은 그대로 두고 표 높이만 자동으로 늘어납니다(<kbd>Ctrl+Z</kbd> 한 번에 글·높이 함께 되돌림).</li>
   <li>행·열 추가/삭제, 병합·해제, 배경색·테두리는 상세 설정 › <b>표 전용 편집</b>에서 합니다.</li>
   <li>엑셀·시트에서 칸을 복사 → 시작 칸 고르기 → <kbd>Ctrl+V</kbd> 하면 표가 작아도 행·열이 자동으로 늘어납니다.</li>
  </ol>`},
 {id:'chart',num:8,title:'그래프·업무 흐름도',kw:'그래프 차트 수치 데이터 엑셀 붙여넣기 방법 업무 흐름도 단계 색 연결선',body:`
  <ol>
   <li>그래프를 고르고 오른쪽 상세 설정에서 형식과 수치를 바꿉니다.</li>
   <li>엑셀에서 칸을 복사해 그래프를 고른 채 <kbd>Ctrl+V</kbd> 하면 수치가 바로 들어갑니다.<br>간편바 <b>[📋 붙여넣기 방법]</b>을 누르면 예시 표와 규칙을 볼 수 있습니다.</li>
   <li>업무 흐름도 칸은 <kbd>Enter</kbd>·<kbd>F2</kbd> 글 편집, <kbd>Delete</kbd> 칸 삭제, <kbd>Esc</kbd> 고르기 해제입니다.</li>
   <li>흐름도를 고르면 간편바에서 전체 글자 크기·도형 색을 바꾸고, 단계를 한 번 더 누르면 그 단계만의 색·글씨색을 바꿉니다.<br>글씨색을 따로 정하지 않으면 바탕 밝기에 맞춰 자동으로 결정됩니다.</li>
  </ol>`},
 {id:'color',num:9,title:'색·테마·그라데이션',kw:'테마 배색 38종 페이지 배경색 그라데이션 투명도 개체 배경',body:`
  <ol>
   <li>위 도구줄에서 테마 배색 38종을 고릅니다.<br>적용 범위는 <b>이 페이지만</b> 또는 <b>문서 전체</b> 중 선택합니다.</li>
   <li><b>페이지 배경</b> 옆 그라데이션 견본 단추를 누르면 페이지 배경 그라데이션을 바로 설정합니다.</li>
   <li>개체·글자·표 칸 그라데이션은 간편바 <b>⋯ 더보기 › 그라데이션</b>에서 설정합니다.<br>'페이지 배경과 같게'로 페이지 색에 다시 맞출 수 있습니다.</li>
  </ol>`},
 {id:'eraser',num:10,title:'지우개',kw:'지우개 투명 지우기 크기 지움 복원 되살리기 Esc',body:`
  <ol>
   <li>위 도구줄 <b>[지우개]</b>를 켜고 개체 위를 끌면 그 부분이 투명해집니다.<br>크기는 작게·보통·크게 중 고르며 <kbd>Esc</kbd>로 끕니다.</li>
   <li><b>[지움 복원]</b>(크기 옆 되돌리기 아이콘)을 누르면 지운 자국을 되살립니다.<br>고른 개체가 여럿이면 모두 함께 되살립니다.</li>
  </ol>`},
 {id:'link',num:11,title:'연결(목차형 발표)',kw:'연결 링크 연결도 목차형 발표 숫자 배지 바로가기 점프',body:`
  <ol>
   <li>개체를 고르고 위 도구줄 <b>[연결]</b>로 이동할 페이지를 이어 줍니다.<br><b>[연결도]</b>로 문서 전체 연결을 한눈에 봅니다.</li>
   <li>첫 페이지에서 시작하는 연결이 있으면 '목차형 문서'가 되어 목차 → 장 → 장 안 페이지 단계로 발표할 수 있습니다.</li>
   <li>연결된 개체의 숫자 배지는 편집 화면에서 고르거나 마우스를 올릴 때만 작게 보입니다.<br>청중용 발표 화면에는 나타나지 않고, 발표자 보기 창에만 보입니다.</li>
  </ol>`},
 {id:'present',num:12,title:'발표',kw:'발표 전체 화면 넘기기 클릭 넘김 발표자 보기 발표 메모 번호 이동 한글 N P',body:`
  <table><thead><tr><th>하고 싶은 것</th><th>키 · 동작</th></tr></thead><tbody>
   <tr><th>다음</th><td>빈 곳 클릭(켬일 때) · <kbd>Space</kbd> · <kbd>Enter</kbd> · <kbd>→</kbd> · <kbd>PageDown</kbd> · <kbd>N</kbd> · 휠 아래</td></tr>
   <tr><th>이전</th><td><kbd>←</kbd> · <kbd>PageUp</kbd> · <kbd>Backspace</kbd> · <kbd>P</kbd> · 휠 위</td></tr>
   <tr><th>처음 · 끝</th><td><kbd>Home</kbd> · <kbd>End</kbd> (<kbd>0</kbd>: 처음)</td></tr>
   <tr><th>원하는 쪽</th><td>숫자 번호를 치고 <kbd>Enter</kbd> (예: <code>1 2 Enter</code> → 12쪽)</td></tr>
   <tr><th>끝내기</th><td><kbd>Esc</kbd> (번호를 치던 중이면 번호만 지움)</td></tr>
  </tbody></table>
  <ul>
   <li>목차형 문서는 <kbd>↑</kbd> 위 단계, <kbd>↓</kbd> 첫 카드, 카드 있는 쪽에서 숫자 <kbd>1~9</kbd>로 해당 카드로 바로 이동합니다.</li>
   <li>발표 도구줄 <b>[클릭 넘김 켬/끔]</b>으로 빈 곳 클릭 넘김을 켜거나 끌 수 있습니다(이 PC에 기억).</li>
   <li>한글 입력 상태여도 <kbd>N</kbd>·<kbd>P</kbd>가 그대로 동작합니다.</li>
   <li><b>[발표자 보기]</b>는 새 창에 현재 화면·다음 화면·발표 메모·지난 시간을 보여 주며, 같은 키로 넘길 수 있습니다.</li>
  </ul>`},
 {id:'save',num:13,title:'저장·내보내기',kw:'저장 HTML Ctrl+S PPT 파워포인트 PDF 인쇄 JSON 자료 저장 임시저장 복구 자동저장',body:`
  <table><thead><tr><th>메뉴 ([저장 ▾])</th><th>쓰임</th></tr></thead><tbody>
   <tr><th>HTML 저장 (<kbd>Ctrl+S</kbd>)</th><td>이어서 고치고 발표할 때. 영상·글꼴까지 한 파일에 담김(권장)</td></tr>
   <tr><th>PPT 저장</th><td>파워포인트에서 수정해야 할 때</td></tr>
   <tr><th>인쇄 · PDF</th><td>나눠 줄 파일. 인쇄 창 대상에서 'PDF로 저장' 선택</td></tr>
   <tr><th>자료만 저장 (JSON)</th><td>글·배치만 가볍게 보관(영상 제외)</td></tr>
   <tr><th>임시저장본 복구</th><td>이 브라우저에 남아 있는 이전 작업 확인·복구</td></tr>
  </tbody></table>
  <div class="pc-manual-note">작업 중 내용은 브라우저에 자동 임시저장됩니다.<br>같은 파일을 다시 열었을 때 임시저장본이 현재 HTML 파일보다 새로우면 바로 복구할지 물어봅니다.<br>다만 임시저장은 복구용이므로 작업이 끝나면 꼭 <b>HTML 저장</b>으로 파일을 보관하세요.</div>`},
 {id:'keys',num:14,title:'단축키',kw:'단축키 키보드 Ctrl Shift Alt Esc Delete Enter F2 Tab 방향키 복사 붙여넣기 잘라내기 전체 선택 묶기 순서',body:''}
]);
function pcEscRe(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');}
function pcManualText(ch){
 if(ch.id==='keys')return PC_KEYMAP.map(k=>`${k.keys} ${k.when} ${k.does}`).join(' ');
 return (ch.title+' '+ch.kw+' '+ch.body.replace(/<[^>]+>/g,' ')).replace(/\s+/g,' ').trim();
}
function pcManualMatch(q){
 const raw=String(q||'').trim();if(!raw)return [];
 const nq=raw.replace(/\s+/g,'').toLowerCase(),parts=raw.toLowerCase().split(/\s+/).filter(Boolean);
 const out=[];
 for(const ch of PC_MANUAL){
  const t=ch.title.replace(/\s+/g,'').toLowerCase(),kw=ch.kw.replace(/\s+/g,'').toLowerCase(),plain=pcManualText(ch),pl=plain.toLowerCase();
  let sc=0;
  if(t.includes(nq))sc=3;
  else if(kw.includes(nq))sc=2;
  else if(pl.includes(raw.toLowerCase())||pl.replace(/\s+/g,'').includes(nq))sc=1.5;
  else if(parts.length>1&&parts.every(w=>pl.includes(w)))sc=1.2;
  if(!sc)continue;
  let snip='';
  if(ch.id==='keys'){
   const hit=PC_KEYMAP.find(k=>(k.keys+' '+k.when+' '+k.does).toLowerCase().includes(parts[0]))||PC_KEYMAP[0];
   snip=hit.keys+' — '+hit.does;
  }else{
   const bodyTxt=ch.body.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
   const idx=bodyTxt.toLowerCase().indexOf(parts[0]);
   snip=idx>=0?(idx>18?'…':'')+bodyTxt.slice(Math.max(0,idx-18),idx+68)+(idx+68<bodyTxt.length?'…':''):bodyTxt.slice(0,72)+'…';
  }
  out.push({id:ch.id,num:ch.num,title:ch.title,snippet:snip.slice(0,92),sc});
 }
 return out.sort((a,b)=>b.sc-a.sc||a.num-b.num);
}
function pcRenderKeysHtml(){
 const rows=PC_KEYMAP.map(k=>`<tr><th>${k.keys.split(' / ').map(s=>`<kbd>${V.esc(s)}</kbd>`).join(' / ')}</th><td>${V.esc(k.when)}</td><td>${V.esc(k.does)}</td></tr>`).join('');
 return `<p>편집 화면·표·흐름도·발표에서 바로 쓰는 단축키입니다.</p><table class="pc-keys-tbl"><thead><tr><th>키</th><th>언제</th><th>하는 일</th></tr></thead><tbody>${rows}</tbody></table>`;
}
function pcMarkHtml(src,q){
 const terms=String(q||'').trim().split(/\s+/).filter(Boolean);if(!terms.length)return src;
 const re=new RegExp('('+terms.map(pcEscRe).join('|')+')','gi');
 return src.replace(/(<[^>]+>)|([^<]+)/g,(m,tag,txt)=>tag?tag:txt.replace(re,'<mark>$1</mark>'));
}
let pcManualCur='start';
function pcEnsureManual(){
 let dlg=document.getElementById('pcManualDialog');
 if(dlg)return dlg;
 dlg=document.createElement('dialog');dlg.id='pcManualDialog';dlg.className='pc-manual-dlg';dlg.setAttribute('aria-labelledby','pcManualTitle');
 const ver=(typeof BUILD_VERSION==='string'?(BUILD_VERSION.match(/v\d+\.\d+\.\d+/)||[''])[0]:'');
 dlg.innerHTML=`<div class="pc-manual-head"><h2 id="pcManualTitle" class="pc-manual-title">페이지공방 사용 설명서${ver?`<span class="pc-manual-ver">${ver}</span>`:''}</h2>`
  +`<div class="pc-manual-tools"><input id="pcManualSearch" class="pc-manual-search" type="search" autocomplete="off" placeholder="설명서 검색 · 예: 엑셀, 표, 단축키, PDF" aria-label="설명서 안 검색">`
  +`<button type="button" class="pc-manual-tour-btn" data-pc-manual-tour>▶ 화면 따라 하기</button></div>`
  +`<button type="button" class="pc-x" data-pc-manual-close aria-label="닫기" title="닫기">✕</button></div>`
  +`<div class="pc-manual-body"><nav class="pc-manual-nav" id="pcManualNav" role="tablist" aria-label="설명서 목차" aria-orientation="vertical">`
  +PC_MANUAL.map(c=>`<button type="button" role="tab" aria-selected="false" data-pc-ch="${c.id}"><span class="pc-mn-num">${c.num}.</span><span>${V.esc(c.title)}</span></button>`).join('')
  +`</nav><div class="pc-manual-pane" id="pcManualPane" role="tabpanel" tabindex="0"></div></div>`;
 document.body.append(dlg);
 dlg.addEventListener('click',e=>{
  if(e.target===dlg||e.target.closest('[data-pc-manual-close]')){dlg.close();return;}
  if(e.target.closest('[data-pc-manual-tour]')){dlg.close();showGuide('tour');return;}
  const tab=e.target.closest('[data-pc-ch]');
  if(tab){const inp=dlg.querySelector('#pcManualSearch');if(inp)inp.value='';pcManualShow(tab.dataset.pcCh,'');return;}
  const hit=e.target.closest('[data-pc-hit]');
  if(hit){const q=dlg.querySelector('#pcManualSearch')?.value||'';if(dlg.querySelector('#pcManualSearch'))dlg.querySelector('#pcManualSearch').value='';pcManualShow(hit.dataset.pcHit,q);}
 });
 dlg.querySelector('#pcManualSearch').addEventListener('input',e=>pcManualRenderSearch(e.target.value));
 return dlg;
}
function pcManualShow(chId,hl=''){
 const dlg=pcEnsureManual(),ch=PC_MANUAL.find(c=>c.id===chId)||PC_MANUAL[0];
 pcManualCur=ch.id;
 for(const b of dlg.querySelectorAll('#pcManualNav [data-pc-ch]')){const on=b.dataset.pcCh===ch.id;b.setAttribute('aria-selected',String(on));if(on)b.scrollIntoView?.({block:'nearest'});}
 const pane=dlg.querySelector('#pcManualPane');
 const raw=ch.id==='keys'?pcRenderKeysHtml():ch.body;
 pane.innerHTML=`<h3><span>${ch.num}.</span> ${V.esc(ch.title)}</h3>`+(hl?pcMarkHtml(raw,hl):raw);
 pane.scrollTop=0;
 if(hl){const m=pane.querySelector('mark');if(m)m.scrollIntoView({block:'center'});}
}
function pcManualRenderSearch(q){
 const dlg=pcEnsureManual(),pane=dlg.querySelector('#pcManualPane');
 if(!String(q||'').trim()){pcManualShow(pcManualCur,'');return;}
 const hits=pcManualMatch(q);
 if(!hits.length){pane.innerHTML=`<div class="pc-manual-empty">'${V.esc(q)}'에 맞는 설명서 내용이 없습니다.<br>다른 낱말로 찾아 보세요(예: 엑셀, 표, 단축키, PDF).</div>`;return;}
 pane.innerHTML=`<h3>검색 결과 (${hits.length}장)</h3><div class="pc-manual-hits">`
  +hits.map(h=>`<button type="button" class="pc-manual-hit" data-pc-hit="${h.id}"><b>${h.num}. ${pcMarkHtml(V.esc(h.title),q)}</b><span>${pcMarkHtml(V.esc(h.snippet),q)}</span></button>`).join('')
  +`</div>`;
 pane.scrollTop=0;
}
function pcOpenManual(chId='start',q=''){
 closeGuide(false);
 const dlg=pcEnsureManual();
 const inp=dlg.querySelector('#pcManualSearch');if(inp)inp.value='';
 pcManualShow(chId,q);
 if(!dlg.open)dlg.showModal();
 requestAnimationFrame(()=>dlg.querySelector('#pcManualNav [aria-selected="true"]')?.focus({preventScroll:true}));
}
window.pcOpenManual=pcOpenManual;
"""

R("""{const anchor=document.querySelector('.header-actions [data-action=new]');if(anchor&&!document.querySelector('[data-action=showGuide]')){const b=document.createElement('button');b.type='button';b.className='ui-btn rv-guide-btn';b.dataset.action='showGuide';b.title='사용법 다시 보기';b.textContent='? 사용법';anchor.before(b);}}
document.addEventListener('click',e=>{const b=e.target.closest?.('[data-action=showGuide]');if(!b)return;e.stopImmediatePropagation();e.preventDefault();showGuide('tour');},true);""",
  MANUAL_JS + """
(function pcHelpMenu(){ /*pc-v12700 #26 드롭다운: ? 사용법 메뉴(저장본 다시 열어도 중복 없음)*/
 const ha=document.querySelector('.header-actions');if(!ha)return;
 let wrap=document.getElementById('pcHelpMenu');
 const anchor=ha.querySelector('[data-action=new]');
 if(!wrap){
  const existing=[...ha.querySelectorAll('[data-action=showGuide]')];
  const btn=existing[0]||document.createElement('button');
  existing.slice(1).forEach(x=>x.remove());
  wrap=document.createElement('div');wrap.id='pcHelpMenu';wrap.className='pc-help-menu';
  btn.type='button';btn.className='ui-btn rv-guide-btn';btn.dataset.action='showGuide';
  btn.setAttribute('aria-haspopup','menu');btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-controls','pcHelpPanel');
  btn.title='사용법 · 설명서 · 단축키';btn.innerHTML='? 사용법 <span class="pc-help-caret" aria-hidden="true">▾</span>';
  wrap.append(btn);
  const panel=document.createElement('div');panel.id='pcHelpPanel';panel.className='pc-help-panel';panel.setAttribute('role','menu');panel.setAttribute('aria-label','사용법');panel.hidden=true;
  panel.innerHTML='<button type="button" class="pc-save-item" role="menuitem" tabindex="-1" data-pc-help="tour"><b>화면 따라 하기</b><small>실제 단추를 가리키는 14단계 안내</small></button>'
   +'<button type="button" class="pc-save-item" role="menuitem" tabindex="-1" data-pc-help="manual"><b>분야별 설명서 (14장)</b><small>기능·사용법 전체 보기 및 검색</small></button>'
   +'<button type="button" class="pc-save-item" role="menuitem" tabindex="-1" data-pc-help="keys"><b>단축키 모아 보기</b><small>편집·표·흐름도·발표 키 한눈에</small></button>';
  wrap.append(panel);
  anchor?anchor.before(wrap):ha.prepend(wrap);
 }else{
  const extra=[...document.querySelectorAll('[data-action=showGuide]')].filter(x=>!wrap.contains(x));
  extra.forEach(x=>x.remove());
 }
 const tog=wrap.querySelector('[data-action=showGuide]'),panel=wrap.querySelector('#pcHelpPanel');
 if(!tog||!panel)return;
 const list=()=>[...panel.querySelectorAll('[data-pc-help]')];
 const open=v=>{panel.hidden=!v;tog.setAttribute('aria-expanded',String(!!v));wrap.classList.toggle('is-open',!!v);if(v)list()[0]?.focus();};
 open(false);
 tog.addEventListener('click',e=>{e.preventDefault();e.stopImmediatePropagation();open(panel.hidden);},true);
 panel.addEventListener('click',e=>{const it=e.target.closest('[data-pc-help]');if(!it)return;e.preventDefault();e.stopPropagation();open(false);
  const k=it.dataset.pcHelp;if(k==='tour')showGuide('tour');else if(k==='keys')pcOpenManual('keys');else pcOpenManual('start');});
 window.addEventListener('click',e=>{if(panel.hidden)return;if(!wrap.contains(e.target))open(false);},true);
 window.addEventListener('keydown',e=>{if(panel.hidden)return;const L=list(),i=L.indexOf(document.activeElement);
  if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();open(false);tog.focus();}
  else if(e.key==='ArrowDown'){e.preventDefault();L[(i+1)%L.length]?.focus();}
  else if(e.key==='ArrowUp'){e.preventDefault();L[(i-1+L.length)%L.length]?.focus();}
  else if(e.key==='Home'){e.preventDefault();L[0]?.focus();}
  else if(e.key==='End'){e.preventDefault();L.at(-1)?.focus();}},true);
})();""")
R("window.RvGuide={show:showGuide,close:closeGuide};",
  "window.RvGuide={show:showGuide,close:closeGuide,manual:pcOpenManual};")
R("#pcSavePanel:not([hidden]),", "#pcSavePanel:not([hidden]),#pcHelpPanel:not([hidden]),")

# ── 6) 상세 설정 '찾기' → 글상자 항목 추가 + 사용 설명서(14장) 함께 검색 ──
R(""" ['개체 경계 점선 보기','페이지 설정 › 보기 설정','경계 점선 테두리 보기 안내','page','viewOptions','']];""",
  """ ['개체 경계 점선 보기','페이지 설정 › 보기 설정','경계 점선 테두리 보기 안내','page','viewOptions',''],
 ['글상자 넣기','위 도구줄 › 글상자','글상자 텍스트 상자 글자 넣기 추가','','','@insertText']];""")
R(""" if(target==='@pagegrad'){$('.ribbon [data-action=pcPageGradient]')?.click();return;}""",
  """ if(target==='@pagegrad'){$('.ribbon [data-action=pcPageGradient]')?.click();return;}
 if(target==='@insertText'){beginPlacement('text');return;}""")
R("""function pcFindRender(){const list=$('#pcFindList'),input=$('#pcFindInput');if(!list||!input)return;const res=pcFindMatch(input.value);
 list.innerHTML=(input.value.trim()?'':'<div class="pc-find-cap">자주 찾는 항목</div>')+(res.length?res.map((r,i)=>`<button type="button" data-pc-find="${PC_FIND.indexOf(r)}" class="${i===0&&input.value.trim()?'is-first':''}"><b>${V.esc(r[0])}</b><small>${V.esc(r[1])}</small></button>`).join(''):'<div class="pc-find-none">찾는 항목이 없습니다. 다른 낱말로 찾아 보세요(예: 배경, 잠금, 수치).</div>');list.hidden=false;}""",
  """function pcFindRender(){const list=$('#pcFindList'),input=$('#pcFindInput');if(!list||!input)return;const q=input.value.trim(),res=pcFindMatch(input.value),docs=q?pcManualMatch(q).slice(0,3):[];
 const uiHtml=res.map((r,i)=>`<button type="button" data-pc-find="${PC_FIND.indexOf(r)}" class="${i===0&&q?'is-first':''}"><b>${V.esc(r[0])}</b><small>${V.esc(r[1])}</small></button>`).join('');
 const docHtml=docs.length?'<div class="pc-find-cap">사용 설명서</div>'+docs.map((d,i)=>`<button type="button" data-pc-find-doc="${d.id}" data-pc-find-q="${V.esc(q)}" class="${!res.length&&i===0?'is-first':''}"><b>📖 ${d.num}. ${V.esc(d.title)}</b><small>${V.esc(d.snippet)}</small></button>`).join(''):'';
 list.innerHTML=(q?'':'<div class="pc-find-cap">자주 찾는 항목</div>')+(uiHtml||docHtml?uiHtml+docHtml:'<div class="pc-find-none">찾는 항목이 없습니다. 다른 낱말로 찾아 보세요(예: 배경, 잠금, 엑셀, 단축키).</div>');list.hidden=false;}""")
R("""if(e.key==='Enter'){e.preventDefault();const f=pcFindMatch(e.target.value)[0];if(f)pcFindGo(f);}""",
  """if(e.key==='Enter'){e.preventDefault();const f=pcFindMatch(e.target.value)[0];if(f){pcFindGo(f);return;}const d=pcManualMatch(e.target.value)[0];if(d){$('#pcFindList').hidden=true;e.target.blur();pcOpenManual(d.id,e.target.value.trim());}}""")
R("""document.addEventListener('pointerdown',e=>{const b=e.target.closest?.('[data-pc-find]');if(b){e.preventDefault();pcFindGo(PC_FIND[Number(b.dataset.pcFind)]);return;}""",
  """document.addEventListener('pointerdown',e=>{const dm=e.target.closest?.('[data-pc-find-doc]');if(dm){e.preventDefault();$('#pcFindList').hidden=true;$('#pcFindInput')?.blur();pcOpenManual(dm.dataset.pcFindDoc,dm.dataset.pcFindQ||'');return;}
 const b=e.target.closest?.('[data-pc-find]');if(b){e.preventDefault();pcFindGo(PC_FIND[Number(b.dataset.pcFind)]);return;}""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.69.0 · 사용법 안내: 굵게·회전 손잡이·실제 예시 양식·마우스 동선·엑셀 설명 자리·영상 애니메이션';", "const BUILD_VERSION='PageCraft v12.70.0 · 사용법 메뉴·앱 안 설명서·글상자 단추·빈 페이지 시작 안내·임시저장 바로 복구·새 문서 양식';")
R('Jungmin Jo · PageCraft v12.69.0</span>', 'Jungmin Jo · PageCraft v12.70.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
