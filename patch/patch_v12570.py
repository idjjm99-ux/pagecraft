"""PageCraft v12.57.0 — 사용법 자동 시연 · 연습 페이지
기준: v12.56.0 Lite.
 1) 연습 페이지: 사용법을 보는 동안 내 문서를 잠시 치워 두고 연습 문서 한 장으로 바꿈.
    끝내면 문서·실행 취소 기록·고름·오른쪽 탭 그대로. 연습 중엔 임시저장·미디어 정리·저장/인쇄/PPT 안 함
 2) 자동 시연: 14단계 모두 가짜 마우스가 실제 단추로 가서 눌러 보임(연습 문서에 실제로 적용). '▶ 다시 보기'
 3) '직접 해 보기': 안내를 걷고 연습 페이지에서 마음대로 → 위 띠 [사용법 이어 보기][내 문서로 돌아가기]
Usage: python3 -I patch/patch_v12570.py <PageCraft_v12.56.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.56.0 · 한 기능 한 자리'" in html, 'needs v12.56.0'
assert 'pc-v12570' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12570*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# ── 1) 저장·미디어 정리 막기(연습 중) ──
R("function saveLocal(){\n const key=", "function saveLocal(){if(window.pcPractice)return; /*pc-v12570 연습 페이지는 임시저장 안 함*/\n const key=")
R("function pruneUnusedRuntimeAssets(){\n const assets=", "function pruneUnusedRuntimeAssets(){if(window.pcPractice)return 0; /*pc-v12570 연습 중엔 내 문서 미디어를 지우지 않음*/\n const assets=")
R("function replaceProject(next,{save=true}={}){\n cancelActivePointerSessions();", "function replaceProject(next,{save=true}={}){if(window.pcPractice)pcPracticeOff(false); /*pc-v12570 새 문서·불러오기 = 연습 끝, 새 문서로*/\n cancelActivePointerSessions();")
R("function saveProjectJSON(){", "function saveProjectJSON(){if(pcPracticeBlock())return;")
R("function saveHTML(){", "function saveHTML(){if(pcPracticeBlock())return;")
R("function printDeck(){", "function printDeck(){if(pcPracticeBlock())return;")
R("async function exportPptx(){if(pxBusy)return;", "async function exportPptx(){if(pcPracticeBlock()||pxBusy)return;")

# ── 2) 사용법 단계: 모두 자동 시연(demo), 연습 페이지 개체를 짚음 ──
R("""{target:'.ribbon [data-action=addPage]',extra:['.ribbon [data-action=template]'],title:""", """{target:'.ribbon [data-action=addPage]',extra:['.ribbon [data-action=template]'],demo:'addPage',title:""")
R("""{target:'#quickBar .quick-payload',extra:['#quickBar [data-quick-move]'],demo:'text',tryLabel:'⋯ 더보기 눌러 보기',title:'글씨',body:'개체를 고르면 바로 위에 <b>간편편집바</b>가 뜹니다. 지금 글상자 하나를 골라 두었어요.<br>""",
  """{target:()=>pcPrEl('pcpr-body'),demo:'text',title:'글씨',body:'개체를 고르면 바로 위에 <b>간편편집바</b>가 뜹니다.<br>""")
R("""demo:'find',tryLabel:"'투명' 쳐 보기",title:'설정 찾기'""", """demo:'find',title:'설정 찾기'""")
R("""{target:'.ribbon [data-action=insert]',title:'도형'""", """{target:'.ribbon [data-action=insert]',demo:'shape',title:'도형'""")
R("""{target:()=>gLabel('페이지 배경'),title:'배경색'""", """{target:()=>gLabel('페이지 배경'),demo:'bg',title:'배경색'""")
R("""{target:'#themeSelect',extra:['#themeScope'],title:'테마'""", """{target:'#themeSelect',extra:['#themeScope'],demo:'theme',title:'테마'""")
R("""{target:'#inspectorTabs [data-inspector-tab=page]',title:'좌우 교환'""", """{target:'#inspectorTabs [data-inspector-tab=page]',demo:'swap',title:'좌우 교환'""")
R("""{target:'#quickBar [data-action=locked]',demo:'lock',tryLabel:'한꺼번에 풀기 창',title:'배치 잠금',body:'잠긴 개체를 골라 두었어요. <b>빨간 자물쇠</b>""",
  """{target:()=>pcPrEl('pcpr-title'),demo:'lock',title:'배치 잠금',body:'잠긴 개체를 고르면 <b>빨간 자물쇠</b>""")
R("""{target:'.ribbon [data-action=insertTable]',extra:['.ribbon [data-action=insertChart]'],title:""", """{target:'.ribbon [data-action=insertTable]',extra:['.ribbon [data-action=insertChart]'],demo:'table',title:""")
R("""{target:'.ribbon [data-action=media]',title:'영상'""", """{target:'.ribbon [data-action=media]',demo:'media',title:'영상'""")
R("""{target:'#inspectorTabs [data-inspector-tab=page]',extra:['#pcFind'],title:'화면 전환 방법'""", """{target:'#inspectorTabs [data-inspector-tab=page]',extra:['#pcFind'],demo:'trans',title:'화면 전환 방법'""")
R("""{target:'.ribbon [data-action=undo]',extra:['.ribbon [data-action=redo]'],title:""", """{target:'.ribbon [data-action=undo]',extra:['.ribbon [data-action=redo]'],demo:'undo',title:""")
R("""{target:'#pcSaveMenu .pc-save-toggle',title:""", """{target:'#pcSaveMenu .pc-save-toggle',demo:'save',title:""")
R("""{target:'.header-actions [data-action=present]',title:""", """{target:'.header-actions [data-action=present]',demo:'present',title:""")

# ── 3) 연습 페이지 + 자동 시연(v12.56 '▶ 해 보기' 자리를 통째로 바꿈) ──
seg, at = cut("let PC_GD=null; /*pc-v12560 사용법: 실제 동작으로 보여 주기*/", "else if(s.demo==='find'){const i=$('#pcFindInput');if(!i)return;const w='투명';let k=0;const tick=()=>{if(!guideOpen())return;i.value=w.slice(0,++k);i.dispatchEvent(new Event('input',{bubbles:true}));if(k<w.length)setTimeout(tick,300);else setTimeout(guidePlace,120);};tick();}}\n")
NEW = r"""let PC_GD=null,PC_RUN=0,PC_PR=null,PC_FREE_AT=0; /*pc-v12570 사용법 자동 시연 · 연습 페이지*/
// 연습 페이지: 내 문서(기록·고름·탭 포함)를 잠시 치워 두고 연습 문서 한 장으로. 끝나면 그대로 되돌림
function pcPrEl(id){return document.querySelector('#stageHost .rv-object[data-object-id="'+id+'"]');}
function pcPracticeProject(){const pal=PALETTES.find(q=>q.id===current().themeId)||PALETTES[0];
 const pr=M.createProject(CATALOG,PALETTES,''),pg=M.createPage(CATALOG[0],pal,0);
 const T=(id,kind,x,y,w,h,text,fs,fw,locked)=>{const o=M.blankObject(kind,x,y,w,h);o.id=id;o.text=text;o.style.fontSize=fs;o.style.fontWeight=fw;o.locked=locked;if(locked)o.role='template-text';o.z=100+pg.objects.length;pg.objects.push(o);return o;};
 T('pcpr-title','text',60,32,1000,58,'연습 페이지',36,800,true);
 T('pcpr-sub','text',60,92,1000,30,'마음껏 눌러 보세요 · 여기서 고친 내용은 내 문서에 남지 않습니다',18,500,true);
 T('pcpr-body','text',60,146,480,96,'이 글상자를 골라 보세요.\n두 번 클릭하면 글을 고칩니다.',24,500,false);
 const sh=T('pcpr-shape','shape',600,146,460,96,'도형',26,700,false);sh.shapeType='rounded';
 pr.pages=[pg];pr.currentPageId=pg.id;pr.title='연습 페이지';return M.validateProject(pr);}
function pcPracticeOn(){if(PC_PR)return;nudgeCommit();geoFlush();cancelActivePointerSessions();if(st.editing)finishEditing(true);if(st.placement)cancelPlacement();
 PC_PR={project:st.project,history:st.history,future:st.future,sel:[...st.selected],tab:st.inspectorTab,pin:st.inspectorTabPinned};
 window.pcPractice=true;st.project=pcPracticeProject();st.history=[];st.future=[];st.selected=new Set();st.tableActive=null;st.tableAnchor=null;st.pendingCreation=null;
 document.documentElement.classList.add('pc-practice');renderAll();}
function pcPracticeOff(restore=true){const d=PC_PR;if(!d)return;
 if(restore){nudgeCommit();geoFlush();cancelActivePointerSessions();if(st.editing)finishEditing(true);if(st.placement)cancelPlacement();pcLockClose();if(!$('#presentation').hidden)closePresentation();const td=$('#templateDialog');if(td?.open)td.close();}
 PC_PR=null;window.pcPractice=false;document.documentElement.classList.remove('pc-practice');$('#pcPracticeBar')?.remove();if(!restore)return;
 st.project=d.project;st.history=d.history;st.future=d.future;st.tableActive=null;st.tableAnchor=null;st.pendingCreation=null;
 st.inspectorTab=d.tab;st.inspectorTabPinned=d.pin;st.selected=new Set(d.sel.filter(id=>current().objects.some(o=>o.id===id)));
 renderAll();setSelection([...st.selected]);}
function pcPracticeBlock(){if(!window.pcPractice)return false;status('연습 페이지는 저장·인쇄하지 않습니다 · [내 문서로 돌아가기] 뒤에 하세요');return true;}
function pcPracticeBar(){$('#pcPracticeBar')?.remove();const b=document.createElement('div');b.id='pcPracticeBar';b.setAttribute('role','status');
 b.innerHTML='<b>연습 페이지</b><span>고친 내용은 내 문서에 남지 않음</span><button type="button" data-pc-pr="guide">사용법 이어 보기</button><button type="button" class="pc-pr-back" data-pc-pr="back">내 문서로 돌아가기</button>';document.body.append(b);pcPracticeBarPlace();}
function pcPracticeBarPlace(){const b=$('#pcPracticeBar'),v=$('#stageViewport');if(!b||!v)return;const r=v.getBoundingClientRect();b.style.left=Math.round(r.left+r.width/2)+'px';b.style.top=Math.round(r.top+10)+'px';}
window.addEventListener('resize',pcPracticeBarPlace);
document.addEventListener('click',e=>{const b=e.target.closest?.('#pcPracticeBar [data-pc-pr]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();
 if(b.dataset.pcPr==='guide'){$('#pcPracticeBar')?.remove();showGuide('tour',PC_FREE_AT);}else{pcPracticeOff(true);status('내 문서로 돌아왔습니다 · 연습 내용은 남지 않음');}},true);
window.pcPracticeOff=pcPracticeOff;
function pcGuideFree(){PC_FREE_AT=guideStep;closeGuide(false,true);pcPracticeBar();status('연습 페이지 · 마음대로 눌러 보세요. 끝나면 위 [내 문서로 돌아가기]');}
// 자동 시연: 가짜 마우스가 실제 단추로 가서 누름. 단계를 넘기거나 닫으면 화면 상태(고름·⋯·찾기 칸·창·탭)만 되돌림
const pcWait=ms=>new Promise(r=>setTimeout(r,matchMedia('(prefers-reduced-motion: reduce)').matches?Math.min(ms,90):ms));
function pcCur(){const root=document.querySelector('.rv-guide');if(!root)return null;let c=root.querySelector('.pc-guide-cursor');
 if(!c){c=document.createElement('div');c.className='pc-guide-cursor';c.setAttribute('aria-hidden','true');c.innerHTML='<svg viewBox="0 0 24 24"><path d="M4.5 2.5 19 11.6l-6.4 1.5 3.6 7.3-2.9 1.4-3.5-7.4-4.8 4.4z"/></svg><i></i>';c.style.left=Math.round(innerWidth/2)+'px';c.style.top=Math.round(innerHeight*.55)+'px';root.append(c);}return c;}
const pcAlive=run=>run===PC_RUN&&guideOpen();
async function pcMove(run,t,ms=700){const el=gq(t);if(!pcAlive(run)||!el||!el.getClientRects().length)return false;const r=el.getBoundingClientRect(),c=pcCur();if(!c)return false;
 c.style.left=Math.round(r.left+Math.min(r.width/2,r.width-6))+'px';c.style.top=Math.round(r.top+Math.min(r.height/2,r.height-4))+'px';await pcWait(ms);return pcAlive(run);}
async function pcTap(run){const c=pcCur();if(!c||!pcAlive(run))return false;c.classList.remove('pc-tap');void c.offsetWidth;c.classList.add('pc-tap');await pcWait(300);return pcAlive(run);}
function pcSee(...t){if(PC_GD)PC_GD.target=t;guidePlace();}
function pcAdd(o){o.z=Math.max(90,...current().objects.map(q=>q.z))+1;mutate(()=>{current().objects.push(o);});return o;}
const PC_DEMO={
 async addPage(run){if(!await pcMove(run,'.ribbon [data-action=addPage]')||!await pcTap(run))return;let id=null;const t=CATALOG.find(x=>x.id===5)||CATALOG[1]||CATALOG[0];
  mutate(()=>{const pg=M.createPage(t,PALETTES.find(q=>q.id===current().themeId)||PALETTES[0],st.project.pages.length);applyRecommendedFonts(pg);st.project.pages.push(pg);id=pg.id;});
  const th=()=>document.querySelector('#pageList [data-page-id="'+id+'"]');th()?.scrollIntoView({block:'nearest'});pcSee(th);await pcMove(run,th);},
 async text(run,d){if(!await pcMove(run,()=>pcPrEl('pcpr-body'))||!await pcTap(run))return;st.qbMore=false;d.picked=1;setSelection(['pcpr-body']);pcSee('#quickBar .quick-payload','#quickBar [data-quick-move]');await pcWait(250);
  if(!await pcMove(run,'#quickBar [data-qb-more]')||!await pcTap(run))return;$('#quickBar [data-qb-more]')?.click();await pcWait(320);if(pcAlive(run))guidePlace();},
 async find(run,d){d.find=1;if(!await pcMove(run,'#pcFindInput')||!await pcTap(run))return;const i=$('#pcFindInput');if(!i)return;
  for(const w of ['투','투명']){i.value=w;i.dispatchEvent(new Event('input',{bubbles:true}));await pcWait(320);if(!pcAlive(run))return;}guidePlace();await pcMove(run,'#pcFindList [data-pc-find]');},
 async shape(run,d){if(!await pcMove(run,'.ribbon [data-action=insert]')||!await pcTap(run))return;const o=M.blankObject('shape',840,272,220,96);o.shapeType='rounded';o.text='새 도형';o.style.fontSize=24;pcAdd(o);
  d.picked=1;setSelection([o.id]);const el=()=>pcPrEl(o.id);pcSee(el);if(!await pcMove(run,el))return;const c=pcCur();c.classList.add('pc-down','pc-drag');
  for(let k=1;k<=7;k++){const p=current().objects.find(q=>q.id===o.id);if(!p||!pcAlive(run))break;mutate(()=>{p.x=840-k*34;},{history:k===7});setSelection([o.id]);await pcMove(run,el,110);}
  c.classList.remove('pc-down','pc-drag');if(pcAlive(run))guidePlace();},
 async bg(run){if(!await pcMove(run,()=>gLabel('페이지 배경'))||!await pcTap(run))return;const i=$('#pageBgColor');if(!i)return;i.value='#FFF4D6';i.dispatchEvent(new Event('change',{bubbles:true}));},
 async theme(run){if(!await pcMove(run,'#themeSelect')||!await pcTap(run))return;const s=$('#themeSelect');if(!s)return;const op=[...s.options].filter(o=>!o.disabled),k=op.findIndex(o=>o.value===s.value),nx=op[(k+4)%op.length];
  if(!nx||nx.value===s.value)return;s.value=nx.value;s.dispatchEvent(new Event('change',{bubbles:true}));},
 async swap(run){const tab='#inspectorTabs [data-inspector-tab=page]';if(!await pcMove(run,tab)||!await pcTap(run))return;$(tab)?.click();await pcWait(250);
  const b=()=>document.querySelector('#inspector [data-action=swapLayout]');b()?.scrollIntoView({block:'nearest'});pcSee(tab,b);if(!await pcMove(run,b)||!await pcTap(run))return;b()?.click();},
 async lock(run,d){if(!await pcMove(run,()=>pcPrEl('pcpr-title'))||!await pcTap(run))return;d.picked=1;setSelection(['pcpr-title']);pcSee('#quickBar [data-action=locked]');await pcWait(250);
  if(!await pcMove(run,'#quickBar [data-action=locked]'))return;await pcWait(600);const r='.ribbon [data-action=pageLockMenu]';if(!await pcMove(run,r)||!await pcTap(run))return;
  pcLockOpen($(r));d.pop=1;pcSee('#pcLockPop .pc-lock-head','#pcLockPop .pc-lock-tip',r);},
 async table(run,d){if(!await pcMove(run,'.ribbon [data-action=insertTable]')||!await pcTap(run))return;const o=pcAdd(M.blankObject('table',60,272,480,200));d.picked=1;setSelection([o.id]);if(st.inspectorTab!=='object')$('#inspectorTabs [data-inspector-tab=object]')?.click();
  await pcWait(200);const el=()=>pcPrEl(o.id),acc=()=>document.querySelector('#inspector details[data-accordion="table"] > summary');pcSee(el);if(!await pcMove(run,el))return;await pcWait(400);
  acc()?.scrollIntoView({block:'center'});pcSee(acc);await pcMove(run,acc);},
 async media(run){if(await pcMove(run,'.ribbon [data-action=media]'))await pcTap(run);},
 async trans(run){const tab='#inspectorTabs [data-inspector-tab=page]';if(!await pcMove(run,tab)||!await pcTap(run))return;$(tab)?.click();await pcWait(250);
  const s=()=>document.querySelector('#inspector [data-prop=transitionType]');const det=s()?.closest('details');if(det&&!det.open)det.open=true;s()?.scrollIntoView({block:'nearest'});pcSee(tab,s);await pcMove(run,s);},
 async undo(run){const u='.ribbon [data-action=undo]',r='.ribbon [data-action=redo]';if(!await pcMove(run,u)||!await pcTap(run))return;$(u)?.click();await pcWait(700);
  if(!await pcMove(run,r)||!await pcTap(run))return;$(r)?.click();},
 async save(run,d){const t='#pcSaveMenu .pc-save-toggle';if(!await pcMove(run,t)||!await pcTap(run))return;if($('#pcSavePanel')?.hidden)$(t)?.click();d.save=1;await pcWait(150);pcSee(t,'#pcSavePanel');await pcMove(run,'#pcSavePanel .pc-save-item');},
 async present(run){if(await pcMove(run,'.header-actions [data-action=present]'))await pcTap(run);}};
function pcGuideUndo(){PC_RUN++;const d=PC_GD;PC_GD=null;pcCur()?.classList.remove('pc-down','pc-drag');if(!d)return;try{
 if(d.pop)pcLockClose();
 if(d.save&&!$('#pcSavePanel')?.hidden)$('#pcSaveMenu .pc-save-toggle')?.click();
 if(d.find){const i=$('#pcFindInput'),l=$('#pcFindList');if(i)i.value='';if(l){l.hidden=true;l.innerHTML='';}}
 if(st.qbMore!==d.qb){st.qbMore=d.qb;pxStore.set('pc-qb-more',d.qb?'1':'0');}
 if(st.inspectorTab!==d.tab){st.inspectorTab=d.tab;st.inspectorTabPinned=d.pin;renderInspector();}
 if(d.picked)setSelection(d.sel);else updateQuickBar();}catch(e){}}
function pcGuideDemo(s){pcGuideUndo();const run=PC_RUN,f=PC_DEMO[s?.demo];if(!f||!PC_PR)return;const d=PC_GD={sel:[...st.selected],qb:st.qbMore,tab:st.inspectorTab,pin:st.inspectorTabPinned};
 setTimeout(()=>{if(pcAlive(run))f(run,d).catch(e=>console.warn('guide demo',e));},380);}
"""
html = html[:at] + NEW + html[at:]
R(""" pcGuideDock(card);}
function pcGuideDock(card){card.style.left=Math.round((innerWidth-card.offsetWidth)/2)+'px';card.style.top='auto';card.style.bottom='28px';card.dataset.arrow='none';}""",
  """ pcGuideDock(card,r);}
function pcGuideDock(card,r){const w=card.offsetWidth,h=card.offsetHeight,left=Math.round((innerWidth-w)/2);card.style.left=left+'px';card.dataset.arrow='none';
 const hit=!!r&&r.bottom+12>innerHeight-28-h&&r.right>left&&r.left<left+w,up=hit&&r.top-12>h+24; /*pc-v12570 짚은 곳을 가리면 카드를 위로, 위가 좁으면 옆으로*/
 if(hit&&!up){if(r.left-16>=w+12)card.style.left=Math.round(r.left-16-w)+'px';else if(innerWidth-r.right-16>=w+12)card.style.left=Math.round(r.right+16)+'px';}
 card.classList.toggle('pc-dock-top',up);card.style.top=up?'12px':'auto';card.style.bottom=up?'auto':'28px';if(document.getElementById('pcToast')?.classList.contains('is-in'))pcToastPlace(document.getElementById('pcToast'));}""")
R("el.style.left=Math.round(cx)+'px';el.style.bottom=Math.round(bottom)+'px';", "el.style.left=Math.round(cx)+'px';el.style.bottom=Math.round(pcToastOverGuide(bottom))+'px';")
R("function pcToastPlace(el){", """function pcToastOverGuide(b){const c=document.querySelector('.rv-guide-card');if(!c||c.classList.contains('pc-dock-top'))return b;const q=c.getBoundingClientRect();return q.height?Math.max(b,innerHeight-q.top+10):b;} /*pc-v12570 사용법 중 알림은 카드 위로*/
function pcToastPlace(el){""")
R(".rv-guide-card{top:auto!important;bottom:28px!important}", ".rv-guide-card:not(.pc-dock-top){top:auto!important;bottom:28px!important}\n.rv-guide-card.pc-dock-top{top:12px;bottom:auto}/* v12.57 짚은 곳을 가리면 위로 */")
R("guideMode='tour';guideStep=i;const s=GUIDE_STEPS[i],last=i===GUIDE_STEPS.length-1;pcGuideDemo(s);",
  "if(!PC_PR)pcPracticeOn();if(typeof pcToastHide==='function')pcToastHide();guideMode='tour';guideStep=i;const s=GUIDE_STEPS[i],last=i===GUIDE_STEPS.length-1;pcGuideDemo(s);")
R("function closeGuide(done=true){pcGuideUndo();", "function closeGuide(done=true,keep=false){pcGuideUndo();if(!keep)pcPracticeOff(true);")
R("function showGuide(mode='tour'){if(guideOpen())return;closeGuide(false);", "function showGuide(mode='tour',at=0){if(guideOpen())return;closeGuide(false,true);")
R("mode==='ask'?guideAsk():guideGo(0);}", "mode==='ask'?guideAsk():guideGo(at);}")
R("""<button type="button" class="rv-guide-skip" data-guide="skip">그만 보기</button></div>
 <h3>${s.title}</h3>""", """<button type="button" class="rv-guide-free" data-guide="free" title="안내를 걷고 연습 페이지에서 마음대로">직접 해 보기</button><button type="button" class="rv-guide-skip" data-guide="skip">그만 보기</button></div>
 <h3>${s.title}</h3>""")
R("""${s.tryLabel?`<button type="button" class="pc-guide-try" data-guide="try">▶ ${s.tryLabel}</button>`:''}""",
  """${s.demo?'<button type="button" class="pc-guide-try" data-guide="try" title="마우스 시연 다시">▶ 다시 보기</button>':''}""")
R("else if(a==='try')pcGuideTry(b);", "else if(a==='try')pcGuideDemo(GUIDE_STEPS[guideStep]);else if(a==='free')pcGuideFree();")
R("<h3>처음 오셨네요!</h3><p>버튼을 하나씩 짚으며 <b>1~2분</b> 동안 사용법을 보여 드릴까요?</p>",
  "<h3>처음 오셨네요!</h3><p><b>연습 페이지</b>에서 마우스가 단추를 직접 눌러 보이며 <b>1~2분</b> 동안 사용법을 보여 드릴까요?<br>내 문서는 그대로예요.</p>")

# ── 4) CSS: 사용법 구역(v12.56 '▶ 해 보기' 규칙 자리) ──
R(""".rv-guide-actions button{white-space:nowrap}.rv-guide-actions .pc-guide-try{flex:none;margin:0 8px 0 auto;background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}/* v12.56 사용법 '▶ 해 보기' */""",
  """.rv-guide-actions button{white-space:nowrap}.rv-guide-actions .pc-guide-try{flex:none;margin:0 8px 0 auto;background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}/* v12.56 사용법 '▶ 해 보기' → v12.57 '▶ 다시 보기' */
.rv-guide-free{flex:none;height:26px;padding:0 10px;border-radius:7px;border:1px solid #F59E0B;background:#FFFBEB;color:#92400E;font:700 12px Pretendard,"Malgun Gothic",sans-serif;cursor:pointer;white-space:nowrap}
.rv-guide-free:hover{background:#FEF3C7}
/* v12.57 자동 시연 마우스 · 연습 페이지 */
.rv-guide .pc-guide-cursor{position:fixed;z-index:3;width:28px;height:28px;margin:-3px 0 0 -4px;pointer-events:none;transition:left .62s cubic-bezier(.45,.05,.25,1),top .62s cubic-bezier(.45,.05,.25,1);filter:drop-shadow(0 3px 5px rgba(0,0,0,.45))}
.rv-guide .pc-guide-cursor svg{display:block;width:28px;height:28px;fill:#fff;stroke:#0F2740;stroke-width:1.5;stroke-linejoin:round;transform-origin:4px 3px;transition:transform .12s}
.rv-guide .pc-guide-cursor i{position:absolute;left:-14px;top:-15px;width:36px;height:36px;border-radius:50%;border:3px solid #FFD166;opacity:0;pointer-events:none}
.rv-guide .pc-guide-cursor.pc-tap i{animation:pc-guide-tap .5s ease-out}
.rv-guide .pc-guide-cursor.pc-tap svg,.rv-guide .pc-guide-cursor.pc-down svg{transform:scale(.86)}
.rv-guide .pc-guide-cursor.pc-drag{transition-duration:.11s;transition-timing-function:linear}
@keyframes pc-guide-tap{0%{opacity:1;transform:scale(.3)}100%{opacity:0;transform:scale(1.3)}}
@media(prefers-reduced-motion:reduce){.rv-guide .pc-guide-cursor{transition:none}.rv-guide .pc-guide-cursor.pc-tap i{animation:none}}
html.pc-practice #stageHost .rv-stage{outline:3px dashed #F59E0B;outline-offset:5px}
#pcPracticeBar{position:fixed;z-index:2900;transform:translateX(-50%);display:flex;align-items:center;gap:10px;padding:6px 6px 6px 14px;border-radius:12px;background:#FFFBEB;border:1px solid #F59E0B;box-shadow:0 8px 24px rgba(146,64,14,.2);font:13px Pretendard,"Malgun Gothic",sans-serif;color:#78350F;white-space:nowrap}
#pcPracticeBar b{color:#92400E;font-weight:800}
#pcPracticeBar button{height:30px;padding:0 12px;border-radius:8px;border:1px solid #FCD34D;background:#fff;color:#78350F;font:700 13px Pretendard,"Malgun Gothic",sans-serif;cursor:pointer}
#pcPracticeBar .pc-pr-back{background:#D97706;border-color:#D97706;color:#fff}
@media(max-width:1199px){#pcPracticeBar span{display:none}}""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.56.0 · 한 기능 한 자리';", "const BUILD_VERSION='PageCraft v12.57.0 · 사용법 자동 시연 · 연습 페이지';")
R('Jungmin Jo · PageCraft v12.56.0</span>', 'Jungmin Jo · PageCraft v12.57.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
