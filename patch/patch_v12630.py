"""PageCraft v12.63.0 — 편집 중 서식·되돌리기
기준: v12.62.0 Lite.
 1) 글 편집 중 커서만 둔 채(고른 글자 없음) 상자 단위 서식 → 편집 그대로 유지
    전: 굵게·밑줄·글자 크기·글꼴·글씨색(직접 고르기)·개체 배경·배경 투명도·줄 간격을 누르면
        상자 전체에 적용되며 편집이 풀림 → 바로 친 글자가 글상자에 안 들어감
    고침: 적용은 지금처럼 상자 전체(옛 문서·저장 데이터 그대로), 끝나면 같은 글상자 편집으로 돌아와
          커서·고른 범위 제자리(pcKeepEditing). 맞춤·흰/검정/자동 글씨색도 같은 길로 모음
 2) 편집 중 Ctrl+Z / Ctrl+Y·Ctrl+Shift+Z
    전: 브라우저 기본 되돌리기 → 고른 글자 서식(span 감싸기)·상자 서식은 안 되돌아가고 엉뚱한 입력만 되돌림
    고침: 편집 시작부터 글상자 안 바뀜(입력·고른 글자 서식·글머리·기호·붙여넣기)을 차례로 기록(PC_EU),
          편집 중 Ctrl+Z는 그 기록을 하나씩 되돌림(입력은 1.5초 묶음). 상자 단위 서식은 앱 기록 한 칸을 같이 되돌림
          기록이 비면 아무것도 안 함(편집 마친 뒤 Ctrl+Z = 지금처럼 앱 되돌리기). 메뉴·오른쪽 클릭 되돌리기도 같은 기록
          위 도구줄 되돌리기·다시 하기 단추도 편집 중 기록이 있으면 같은 기록
Usage: python3 -I patch/patch_v12630.py <PageCraft_v12.62.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.62.0 · 색 → 그라데이션 순서 고침'" in html, 'needs v12.62.0'
assert 'pc-v12630' not in html, 'already patched'

# ── 공용: 편집 중 기록(PC_EU) · 상자 서식 뒤 편집 유지(pcKeepEditing) ──
HELP = r"""/*pc-v12630 편집 중 되돌리기 기록 + 상자 서식 뒤 편집 유지*/
let PC_EU={id:null,u:[],r:[],last:null,obs:null,node:null,keep:false,typing:false,mute:false};
function pcEUNode(){return st.editing?$(`#stageHost .rv-object[data-object-id="${CSS.escape(st.editing.id)}"] .rv-text-content`):null;}
function pcEUOff(node,c,o){const m=document.createRange();m.selectNodeContents(node);try{m.setEnd(c,o);}catch(e){return 0;}return m.toString().length;}
function pcEUSnap(node){const s=getSelection();let r=s&&s.rangeCount&&node.contains(s.anchorNode)?s.getRangeAt(0):st.selectionRange;if(r&&!node.contains(r.startContainer))r=null;
 return {html:node.innerHTML,s:r?pcEUOff(node,r.startContainer,r.startOffset):null,e:r?pcEUOff(node,r.endContainer,r.endOffset):null};}
function pcEUPos(node,off){const w=document.createTreeWalker(node,NodeFilter.SHOW_TEXT);let n,left=off,last=null;while((n=w.nextNode())){last=n;if(left<=n.nodeValue.length)return [n,left];left-=n.nodeValue.length;}return last?[last,last.nodeValue.length]:[node,node.childNodes.length];}
function pcEUSel(node,sn){node.focus({preventScroll:true});if(sn.s==null)return;const a=pcEUPos(node,sn.s),z=pcEUPos(node,sn.e??sn.s),r=document.createRange();r.setStart(a[0],a[1]);r.setEnd(z[0],z[1]);const s=getSelection();s.removeAllRanges();s.addRange(r);st.selectionRange=r.cloneRange();}
function pcEURec(){const node=PC_EU.node;if(!node||!node.isConnected||PC_EU.mute||!PC_EU.obs)return;PC_EU.obs.takeRecords();
 const cur=pcEUSnap(node),last=PC_EU.last,typing=PC_EU.typing;PC_EU.typing=false;if(!last||cur.html===last.html){if(last){last.s=cur.s;last.e=cur.e;}else PC_EU.last=cur;return;}
 const now=performance.now(),top=PC_EU.u[PC_EU.u.length-1];
 if(typing&&top&&top.t==='dom'&&top.typing&&now-top.at<1500&&!PC_EU.r.length){top.b=cur;top.at=now;}
 else{PC_EU.u.push({t:'dom',a:last,b:cur,typing,at:now});if(PC_EU.u.length>100)PC_EU.u.shift();}
 PC_EU.r.length=0;PC_EU.last=cur;}
function pcEUWatch(node){PC_EU.obs?.disconnect();PC_EU.node=node;PC_EU.last=pcEUSnap(node);PC_EU.obs=new MutationObserver(pcEURec);PC_EU.obs.observe(node,{childList:true,characterData:true,subtree:true,attributes:true});}
function pcEUStart(id,node){if(!PC_EU.keep||PC_EU.id!==id){PC_EU.id=id;PC_EU.u=[];PC_EU.r=[];}pcEUWatch(node);}
function pcEUSet(node,sn){PC_EU.mute=true;try{if(node.innerHTML!==sn.html)node.innerHTML=sn.html;pcEUSel(node,sn);}finally{PC_EU.obs?.takeRecords();PC_EU.mute=false;}PC_EU.last=pcEUSnap(node);}
function pcEUReedit(id){PC_EU.keep=true;try{beginEditing(id);}finally{PC_EU.keep=false;}return pcEUNode();}
function pcKeepEditing(fn){ /*상자 단위 서식: 적용은 상자 전체, 끝나면 같은 글상자 편집·커서 제자리. 앱 기록이 생겼으면 편집 중 되돌리기 한 칸으로*/
 const node=st.editing?pcEUNode():null;if(!node)return fn();const id=st.editing.id;pcEURec();const a=pcEUSnap(node),h0=st.history[st.history.length-1];
 const res=fn();if(!obj(id))return res;
 let n2=st.editing&&st.editing.id===id?pcEUNode():null;const again=!n2||n2!==node;if(again)n2=pcEUReedit(id);if(!n2)return res;
 if(again)pcEUSet(n2,{html:n2.innerHTML,s:a.s,e:a.e});else pcEURec();
 const hb=st.history[st.history.length-1];if(hb!==h0){const b=pcEUSnap(n2);PC_EU.u.push({t:'app',a,b,hb});PC_EU.r.length=0;PC_EU.last=b;}
 updateQuickBar();return res;}
function pcEditUndo(redo){ /*편집 중 Ctrl+Z·Ctrl+Y: 편집 기록 하나. 처리했으면 true*/
 let node=st.editing?pcEUNode():null;if(!node)return false;if(PC_EU.id!==st.editing.id||PC_EU.node!==node){pcEUStart(st.editing.id,node);}
 pcEURec();const from=redo?PC_EU.r:PC_EU.u,to=redo?PC_EU.u:PC_EU.r,x=from.pop();
 if(!x){status(redo?'다시 할 편집이 없습니다':'편집 중 되돌릴 것이 없습니다 · 편집을 마친 뒤 Ctrl+Z는 이전 작업을 되돌립니다');return true;}
 const goal=redo?x.b:x.a;
 if(x.t==='app'){const hs=redo?st.future:st.history,mark=redo?x.fb:x.hb;
  if(hs[hs.length-1]!==mark){PC_EU.u=[];PC_EU.r=[];status('편집 중 기록이 바뀌어 되돌릴 수 없습니다 · 편집을 마친 뒤 Ctrl+Z');return true;}
  const id=st.editing.id;st.editing=null;st.selectionRange=null;
  let prev;try{prev=deps.history.step(st,redo);}catch(e){console.error(e);prev=null;}
  if(prev){++mediaDocumentGeneration;mediaImportTokens.clear();st.project=prev;saveLocal();pruneUnusedRuntimeAssets();}
  renderAll();if(redo)x.hb=st.history[st.history.length-1];else x.fb=st.future[st.future.length-1];
  node=pcEUReedit(id);if(!node)return true;}
 pcEUSet(node,goal);to.push(x);updateQuickBar();pcAlignSync?.();
 status(redo?'다시 하기 · 편집 중':'되돌리기 · 편집 중');return true;}
document.addEventListener('beforeinput',e=>{const n=PC_EU.node;if(!st.editing||!n||!n.isConnected||!n.contains(e.target))return;
 if(e.inputType==='historyUndo'||e.inputType==='historyRedo'){e.preventDefault();pcEditUndo(e.inputType==='historyRedo');return;}
 pcEURec();if(/^(insertText|insertComposition|insertReplacementText|deleteContent|deleteWord|deleteSoft|deleteHard)/.test(e.inputType))PC_EU.typing=true;},true); /*입력 한 번 = 바로 뒤 바뀜 하나만 '입력'으로 셈*/
document.addEventListener('selectionchange',()=>{const n=PC_EU.node;if(st.editing&&n&&n.isConnected&&!PC_EU.mute)pcEURec();});
"""
R("function formatText(key,value){", HELP + "function formatText(key,value){")

# ── 1) 커서만 있을 때 상자 단위 서식 → 편집 유지 ──
R("const grow=key==='fontSize'?pcFontGrow(o,M.clamp(Number(value),10,128)):null;\n mutate(",
  "const grow=key==='fontSize'?pcFontGrow(o,M.clamp(Number(value),10,128)):null;\n pcKeepEditing(()=>mutate(")
R("if(key==='fontFamily')o.style.fontManual=true}});}\nfunction makeObject(",
  "if(key==='fontFamily')o.style.fontManual=true}}));}\nfunction makeObject(")
R("function setLineHeight(v){const list=selected().filter(o=>['text','shape'].includes(o.kind));if(!list.length)return;mutate(()=>{for(const o of list){const t=current().objects.find(x=>x.id===o.id);if(!t)continue;if(v==='')delete t.style.lineHeight;else t.style.lineHeight=Number(v);}});}",
  "function setLineHeight(v){const list=selected().filter(o=>['text','shape'].includes(o.kind));if(!list.length)return;pcKeepEditing(()=>mutate(()=>{for(const o of list){const t=current().objects.find(x=>x.id===o.id);if(!t)continue;if(v==='')delete t.style.lineHeight;else t.style.lineHeight=Number(v);}}));}")
# 개체 배경·배경 투명도 등(이벤트 모듈의 change에서 부름) → 앱이 넘기는 함수를 감쌈(편집 중일 때만 동작 달라짐)
R("  tableCellGradient,setProperty,applyThemeChoice,renderTemplateChooser,\n  formatText,setBgTransparency,selectOne,",
  "  tableCellGradient,setProperty:(...a)=>pcKeepEditing(()=>setProperty(...a)),applyThemeChoice,renderTemplateChooser,\n  formatText,setBgTransparency:(...a)=>pcKeepEditing(()=>setBgTransparency(...a)),selectOne,")
# 맞춤(편집 중): 기록만 같은 길로(편집 원래 유지)
R("if(st.editing){const o=list[0],before=JSON.stringify(st.project);o.style.textAlign=v;if(deps.history.commit(st,before))saveLocal();\n  const c=$(`#stageHost .rv-object[data-object-id=\"${CSS.escape(o.id)}\"] .rv-text-content`);if(c)c.style.textAlign=v;pcAlignSync();status('글자 '+name+' 맞춤');return true;}",
  "if(st.editing)return pcKeepEditing(()=>{const o=list[0],before=JSON.stringify(st.project);o.style.textAlign=v;if(deps.history.commit(st,before))saveLocal();\n  const c=$(`#stageHost .rv-object[data-object-id=\"${CSS.escape(o.id)}\"] .rv-text-content`);if(c)c.style.textAlign=v;pcAlignSync();status('글자 '+name+' 맞춤');return true;});")
# 흰·검정·자동 글씨색(상자 전체, 편집 중): 직접 다시 열던 것 → 같은 길
R("const id=o.id,caret=pcCaretGet(node);pcTcWhole38(color);\n if(!obj(id))return;beginEditing(id);const again=pcTcEditNode(obj(id));if(again){pcCaretSet(again,caret);again.focus({preventScroll:true});}\n",
  "pcKeepEditing(()=>pcTcWhole38(color)); /*pc-v12630*/\n")

# ── 2) 편집 시작 = 기록 시작, 편집 중 Ctrl+Z·Ctrl+Y, 도구줄 단추 ──
R("st.selectionRange=range.cloneRange();markSelection();updateQuickBar();}\nfunction finishEditing",
  "st.selectionRange=range.cloneRange();pcEUStart(id,content);markSelection();updateQuickBar();}\nfunction finishEditing")
R("if(st.editing){if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();finishEditing(true)}return;}",
  "if(st.editing){if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();finishEditing(true)}\n  else if((e.ctrlKey||e.metaKey)&&!e.altKey&&/^[zy]$/i.test(e.key)&&!e.isComposing&&e.keyCode!==229&&e.target.closest?.('.rv-text-content')){e.preventDefault();pcEditUndo(e.key.toLowerCase()==='y'||e.shiftKey);} /*pc-v12630*/\n  return;}")
R("case 'undo':undo();break;case 'redo':undo(true);break;",
  "case 'undo':if(!(st.editing&&PC_EU.u.length&&pcEditUndo(false)))undo();break;case 'redo':if(!(st.editing&&PC_EU.r.length&&pcEditUndo(true)))undo(true);break;")
R("{keys:'Ctrl+Z / Ctrl+Y·Ctrl+Shift+Z',when:'편집 화면',does:'되돌리기 / 다시 하기',where:'pcKeyEditor'},",
  "{keys:'Ctrl+Z / Ctrl+Y·Ctrl+Shift+Z',when:'편집 화면',does:'되돌리기 / 다시 하기',where:'pcKeyEditor'},\n {keys:'Ctrl+Z / Ctrl+Y·Ctrl+Shift+Z',when:'글 편집 중',does:'편집 중 바꾼 것(입력·서식·글머리) 하나씩 되돌리기 / 다시 하기',where:'pcKeyEditor · pcEditUndo'},")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.62.0 · 색 → 그라데이션 순서 고침';", "const BUILD_VERSION='PageCraft v12.63.0 · 편집 중 서식·되돌리기';")
R('Jungmin Jo · PageCraft v12.62.0</span>', 'Jungmin Jo · PageCraft v12.63.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
