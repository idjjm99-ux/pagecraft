"""PageCraft v12.64.0 — 끌어 여러 개 고르기·Ctrl+X/A/G·앞뒤 순서 키·그림 자동 줄이기·그룹 해제 단추 바로잡기
기준: v12.63.0 Lite.
 1) 빈 곳 끌어 여러 개 고르기: 페이지 바탕·바깥 회색에서 끌면 사각형 안에 다 들어간 개체를 고름
    - Shift·Ctrl 누르고 끌면 지금 고른 것에 더함, Esc로 취소(원래 선택으로)
    - 잠긴 개체는 안 잠긴 게 하나도 없을 때만 고름(양식 바탕 글이 같이 잡혀 못 움직이는 것 막음)
    - 그룹은 구성원이 전부 들어가야 고름. 끄는 동안 잡힐 개체를 미리 표시
 2) 단축키(글 편집·입력 칸 밖, 발표 밖): Ctrl+A 모두 고르기(잠긴 것 빼고, 한 번 더: 모두) · Ctrl+X 잘라내기
    · Ctrl+G / Ctrl+Shift+G 묶기·풀기 · Ctrl+] / Ctrl+[ 한 칸 앞·뒤(Shift: 맨 앞·맨 뒤). 키는 e.code(한글 입력 상태에서도 같음)
 3) 그림 자동 줄이기: 긴 변 2560px 넘으면 줄임, 1.5MB 넘는 JPEG은 다시 압축, BMP는 PNG로.
    PNG는 PNG 그대로(글자 캡처 선명), 줄인 PNG가 2MB 넘고 투명한 곳 없으면 JPEG이 절반 이하일 때만 JPEG.
    원본보다 작아질 때만 바꿈. 파일 넣기·끌어 놓기·Ctrl+V 모두(importMedia 한 곳)
 4) '그룹 해제' 단추: 고른 개체 중 묶인 게 없으면 꺼짐(전: 늘 켜져 눌러도 무반응).
    묶기·풀기·앞으로·뒤로 단추 풍선말에 단축키(단축키 표 PC_KEYMAP의 act에서 자동)
 저장 데이터 형식 그대로(새 필드 없음)
Usage: python3 -I patch/patch_v12640.py <PageCraft_v12.63.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.63.0 · 정리: 겹친 CSS 규칙·덧씌운 함수 합침(동작 그대로)'" in html, 'needs v12.63.0'
assert 'pc-v12640' not in html, 'already patched'

# ── CSS: 그룹 테두리 규칙 옆(선택 표시 구역)에 끌어 고르기 사각형 ──
R(".rv-group-bounds{position:absolute;z-index:14000;box-sizing:border-box;border:2px solid #1374be;background:rgba(33,138,213,.06);pointer-events:none;}\n",
  ".rv-group-bounds{position:absolute;z-index:14000;box-sizing:border-box;border:2px solid #1374be;background:rgba(33,138,213,.06);pointer-events:none;}\n"
  "/* 빈 곳 끌어 여러 개 고르기(v12.64) */\n"
  ".pc-marquee{position:fixed;z-index:14001;box-sizing:border-box;border:1px solid #1374be;background:rgba(33,138,213,.1);border-radius:2px;pointer-events:none;}\n"
  "html.pc-marqueeing,html.pc-marqueeing *{user-select:none}\n")

# ── 4) 그룹 해제 단추: 묶인 게 없으면 꺼짐 + 단축키 풍선말 ──
R('<button class="inspect-button" data-action="groupObjects" ${selectedCount<2?\'disabled\':\'\'}>그룹 만들기</button><button class="inspect-button" data-action="ungroupObjects">그룹 해제</button><button class="inspect-button" data-action="front">앞으로</button><button class="inspect-button" data-action="back">뒤로</button>',
  '<button class="inspect-button" data-action="groupObjects" ${selectedCount<2?\'disabled\':\'\'}>그룹 만들기</button><button class="inspect-button" data-action="ungroupObjects" ${selected().some(x=>x.groupId)?\'\':\'disabled\'}>그룹 해제</button><button class="inspect-button" data-action="front">앞으로</button><button class="inspect-button" data-action="back">뒤로</button>')

# ── 3) 그림 자동 줄이기 ──
R("async function importMedia(file,id=st.mediaTarget,place=null){",
  "/*pc-v12640 큰 그림 줄이기: 긴 변 2560px 넘으면 줄임 · 1.5MB 넘는 JPEG 다시 압축 · BMP → PNG. PNG는 PNG 그대로(줄인 PNG가 2MB 넘고 불투명하면\n"
  " JPEG이 절반 이하일 때만 JPEG). 원본보다 작을 때만 바꿈. 사진 방향(EXIF)은 그릴 때 반영됨*/\n"
  "const PC_IMG_MAX=2560,PC_IMG_JPEG_MAX=1.5*1048576;let PC_SHRINK_NOTE='';\n"
  "function pcDataBytes(u){const i=String(u||'').indexOf(',');return i<0?0:Math.floor((u.length-i-1)*3/4);}\n"
  "function pcBytesLabel(n){return n>=1048576?(n/1048576).toFixed(1)+'MB':Math.max(1,Math.round(n/1024))+'KB';}\n"
  "async function pcImgShrink(src){\n"
  " const m=/^data:image\\/(jpeg|jpg|png|webp|bmp|x-ms-bmp);base64,/i.exec(src||'');if(!m)return null;\n"
  " const type=m[1].toLowerCase(),jpeg=type==='jpeg'||type==='jpg',bmp=type.includes('bmp'),old=pcDataBytes(src);\n"
  " const img=new Image();img.src=src;try{await img.decode();}catch(e){return null;}\n"
  " const w=img.naturalWidth,h=img.naturalHeight;if(!w||!h)return null;\n"
  " const k=Math.min(1,PC_IMG_MAX/Math.max(w,h));if(k===1&&!bmp&&!(jpeg&&old>PC_IMG_JPEG_MAX))return null;\n"
  " const nw=Math.max(1,Math.round(w*k)),nh=Math.max(1,Math.round(h*k)),c=document.createElement('canvas');c.width=nw;c.height=nh;\n"
  " const g=c.getContext('2d');g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(img,0,0,nw,nh);\n"
  " let out;if(jpeg)out=c.toDataURL('image/jpeg',.88);\n"
  " else{out=c.toDataURL('image/png');if(pcDataBytes(out)>2*1048576){const d=g.getImageData(0,0,nw,nh).data;let opaque=true;for(let i=3;i<d.length;i+=4)if(d[i]<255){opaque=false;break;}\n"
  "  if(opaque){const j=c.toDataURL('image/jpeg',.9);if(pcDataBytes(j)<pcDataBytes(out)*.5)out=j;}}}\n"
  " c.width=c.height=0;const now=pcDataBytes(out);if(!/^data:image\\/(png|jpeg);base64,/.test(out)||now>=old)return null;\n"
  " return {src:out,ext:out.startsWith('data:image/jpeg')?'jpg':'png',note:'큰 그림 줄임 '+pcBytesLabel(old)+' → '+pcBytesLabel(now)+(k<1?` (${w}×${h} → ${nw}×${nh})`:'')};}\n"
  "async function importMedia(file,id=st.mediaTarget,place=null){")
R("  const src=await deps.mediaInput.read(file);\n  if(!stillValidTarget())return false;\n",
  "  let src=await deps.mediaInput.read(file);\n  if(!stillValidTarget())return false;\n"
  "  let shrunk=null;PC_SHRINK_NOTE='';if(kind==='image'){try{shrunk=await pcImgShrink(src);}catch(e){shrunk=null;}if(shrunk){src=shrunk.src;PC_SHRINK_NOTE=shrunk.note;}if(!stillValidTarget())return false;}\n")
R("item.media={assetRef:ref,posterRef:posterRef||undefined,name:file.name,",
  "item.media={assetRef:ref,posterRef:posterRef||undefined,name:shrunk?String(file.name||'그림').replace(/\\.[a-z0-9]+$/i,'')+'.'+shrunk.ext:file.name,")
R("  if(!okay)return false;\n  return true;\n }catch(err){\n  // An already superseded import",
  "  if(!okay)return false;\n  if(shrunk)status(shrunk.note);\n  return true;\n }catch(err){\n  // An already superseded import")
R("if(ok)status(target?'고른 그림 칸에 붙여넣은 그림을 넣었습니다 · Ctrl+Z로 되돌리기':'그림을 붙여넣었습니다 · '+(mp?'마우스 위치':'페이지 가운데')+' · Ctrl+Z로 되돌리기');",
  "if(ok)status((target?'고른 그림 칸에 붙여넣은 그림을 넣었습니다':'그림을 붙여넣었습니다 · '+(mp?'마우스 위치':'페이지 가운데'))+(PC_SHRINK_NOTE?' · '+PC_SHRINK_NOTE:'')+' · Ctrl+Z로 되돌리기');")

# ── 2) 단축키: 잘라내기도 앱 복사 표시를 클립보드에(복사와 같은 처리기) ──
R("window.addEventListener('copy',e=>{if(!PC_PASTE.copyAt||performance.now()-PC_PASTE.copyAt>1000)return;PC_PASTE.copyAt=0;if(!PC_PASTE.marker||!e.clipboardData)return;e.clipboardData.setData('text/plain',PC_PASTE.marker);PC_PASTE.unsynced=false;e.preventDefault();},true);",
  "function pcCopyMarker(e){if(!PC_PASTE.copyAt||performance.now()-PC_PASTE.copyAt>1000)return;PC_PASTE.copyAt=0;if(!PC_PASTE.marker||!e.clipboardData)return;e.clipboardData.setData('text/plain',PC_PASTE.marker);PC_PASTE.unsynced=false;e.preventDefault();}\n"
  "window.addEventListener('copy',pcCopyMarker,true);window.addEventListener('cut',pcCopyMarker,true);/*pc-v12640 Ctrl+X도 같은 표시*/")
R("if(k==='d'){e.preventDefault();cloneObject();return}}",
  "if(k==='d'){e.preventDefault();cloneObject();return}if(pcKeyMore(e))return;}")
R(" {keys:'Delete·Backspace',when:'개체 선택',does:'삭제',where:'pcKeyEditor',act:'deleteObject'},\n",
  " {keys:'Delete·Backspace',when:'개체 선택',does:'삭제',where:'pcKeyEditor',act:'deleteObject'},\n"
  " {keys:'Ctrl+X',when:'개체 선택(흐름도 칸 고른 때 빼고)',does:'잘라내기 (복사 후 삭제 · Ctrl+V로 붙여넣기)',where:'pcKeyMore'},\n"
  " {keys:'Ctrl+A',when:'편집 화면(글 편집·입력 칸 밖)',does:'이 페이지 개체 모두 선택 (잠긴 개체 빼고, 한 번 더: 잠긴 것까지)',where:'pcKeyMore'},\n"
  " {keys:'Ctrl+G',when:'개체 2개 이상 선택',does:'그룹 만들기',where:'pcKeyMore',act:'groupObjects'},\n"
  " {keys:'Ctrl+Shift+G',when:'묶인 개체 선택',does:'그룹 해제',where:'pcKeyMore',act:'ungroupObjects'},\n"
  " {keys:'Ctrl+]',when:'개체 선택',does:'한 칸 앞으로 (Ctrl+Shift+]: 맨 앞)',where:'pcKeyMore',act:'front'},\n"
  " {keys:'Ctrl+[',when:'개체 선택',does:'한 칸 뒤로 (Ctrl+Shift+[: 맨 뒤)',where:'pcKeyMore',act:'back'},\n"
  " {keys:'빈 곳 끌기 (Shift·Ctrl: 더하기 · Esc: 취소)',when:'편집 화면',does:'사각형 안에 다 들어간 개체 선택 (잠긴 개체는 안 잠긴 게 없을 때만)',where:'pcMarquee'},\n")

# ── 1) 빈 곳 끌어 고르기 + 2) 단축키 처리 ──
R("// Exposed only for tests and scripted diagnostics, not a second editing engine.\nwindow.Revival={",
  r"""/* ── pc-v12640 빈 곳 끌어 여러 개 고르기 ── */
// 빈 곳(페이지 바탕·바깥 회색)에서 끌면 사각형 안에 다 들어간 개체를 고름. Shift·Ctrl: 지금 고른 것에 더함, Esc: 취소.
// 잠긴 개체는 안 잠긴 게 하나도 없을 때만(양식 바탕 글이 같이 잡혀 못 움직이는 것 막음). 그룹은 구성원이 전부 들어가야 고름.
// 누를 때는 기록만, 5px 넘게 움직여야 시작 → 그냥 누르기(선택 해제)·개체 끌기·손잡이·배치·지우개는 예전 그대로.
let PC_MQ=null,PC_MQ_CLICK=0;
function pcMqHits(r){const page=current(),map=new Map(page.objects.map(o=>[o.id,o])),hits=[];
 for(const el of $$('#stageHost .rv-object')){const o=map.get(el.dataset.objectId);if(!o||o.hidden||o.unplaced)continue;
  const b=el.getBoundingClientRect();if(!b.width&&!b.height)continue;
  if(b.left>=r.l-1&&b.right<=r.r+1&&b.top>=r.t-1&&b.bottom<=r.b+1)hits.push(o);}
 const inside=new Set(hits.map(o=>o.id));
 const whole=hits.filter(o=>!o.groupId||page.objects.every(x=>x.groupId!==o.groupId||inside.has(x.id)));
 const free=whole.filter(o=>!positionLocked(o,map));
 return {pick:free.length?free:whole,skipped:free.length?whole.length-free.length:0};}
function pcMqEnd(cancel){const d=PC_MQ;PC_MQ=null;document.documentElement.classList.remove('pc-marqueeing');$('#pcMarquee')?.remove();
 if(!d||!d.on)return;PC_MQ_CLICK=performance.now()+400;
 if(cancel){if(d.prev.length)setSelection(d.prev);else markSelection();return;}
 const {pick,skipped}=d.res||{pick:[],skipped:0};
 setSelection([...new Set([...d.prev,...pick.map(o=>o.id)])]);const n=st.selected.size;
 status(pick.length?n+'개 선택'+(skipped?' · 잠긴 개체 '+skipped+'개 뺌(Shift+클릭으로 더하기)':'')+(n>1?' · 함께 옮기기 · Ctrl+G 묶기':''):'사각형 안에 다 들어간 개체가 없습니다');}
window.addEventListener('pointerdown',e=>{if(PC_MQ)pcMqEnd(true);
 if(e.button!==0||e.altKey||st.eraserMode||st.placement||!$('#presentation').hidden||document.querySelector('dialog[open]'))return;
 const vp=$('#stageViewport'),t=e.target;if(!vp||!t?.closest?.('#stageViewport'))return;
 if(t.closest('.rv-object,.rv-obj-handle,.pc-rot-handle,.rv-group-resize-handle,#quickBar,button,input,select,textarea,a,label,[contenteditable=true],[data-cell-editable]'))return;
 if(t===vp&&(e.offsetX>vp.clientWidth||e.offsetY>vp.clientHeight))return; // 스크롤 막대
 PC_MQ={id:e.pointerId,x:e.clientX,y:e.clientY,prev:(e.shiftKey||e.ctrlKey||e.metaKey)?[...st.selected]:[],on:false,res:null};},true);
window.addEventListener('pointermove',e=>{const d=PC_MQ;if(!d||e.pointerId!==d.id)return;
 if(!d.on){if(Math.hypot(e.clientX-d.x,e.clientY-d.y)<5)return;
  if(st.drag||st.groupResize||st.tableResize||st.placeStart||st.eraserDrawing||(typeof PC_ROT!=='undefined'&&PC_ROT)||st.editing){PC_MQ=null;return;}
  d.on=true;document.documentElement.classList.add('pc-marqueeing');try{getSelection()?.removeAllRanges();}catch(err){}
  const box=document.createElement('div');box.id='pcMarquee';box.className='pc-marquee';document.body.append(box);hideMenus();}
 const vr=$('#stageViewport').getBoundingClientRect(),cx=M.clamp(e.clientX,vr.left,vr.right),cy=M.clamp(e.clientY,vr.top,vr.bottom);
 const r={l:Math.min(d.x,cx),r:Math.max(d.x,cx),t:Math.min(d.y,cy),b:Math.max(d.y,cy)},box=$('#pcMarquee');
 if(box)Object.assign(box.style,{left:r.l+'px',top:r.t+'px',width:(r.r-r.l)+'px',height:(r.b-r.t)+'px'});
 d.res=pcMqHits(r);const on=new Set([...d.prev,...d.res.pick.map(o=>o.id)]);
 for(const el of $$('#stageHost .rv-object'))el.classList.toggle('rv-selected',on.has(el.dataset.objectId));
 e.preventDefault();},{capture:true,passive:false});
window.addEventListener('pointerup',e=>{if(PC_MQ&&e.pointerId===PC_MQ.id)pcMqEnd(false);},true);
window.addEventListener('pointercancel',e=>{if(PC_MQ&&e.pointerId===PC_MQ.id)pcMqEnd(true);},true);
window.addEventListener('blur',()=>{if(PC_MQ)pcMqEnd(true);});
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&PC_MQ?.on){e.preventDefault();e.stopImmediatePropagation();pcMqEnd(true);}},true);
// 끈 뒤 따라오는 click 한 번은 버림(놓은 자리 개체가 대신 골라지지 않게)
window.addEventListener('click',e=>{if(!PC_MQ_CLICK)return;const late=performance.now()>PC_MQ_CLICK;PC_MQ_CLICK=0;if(late)return;e.stopImmediatePropagation();e.preventDefault();},true);
/* ── pc-v12640 단축키: Ctrl+A·X·G·]·[ (pcKeyEditor가 글 편집·입력 칸·발표는 먼저 걸러냄, 키는 e.code라 한글 상태에서도 같음) ── */
function pcSelectAll(){const page=current(),map=new Map(page.objects.map(o=>[o.id,o])),shown=new Set($$('#stageHost .rv-object').map(el=>el.dataset.objectId));
 const all=page.objects.filter(o=>shown.has(o.id)&&!o.hidden&&!o.unplaced);if(!all.length){status('이 페이지에 고를 개체가 없습니다');return;}
 const free=all.filter(o=>!positionLocked(o,map)),again=free.length&&free.length===st.selected.size&&free.every(o=>st.selected.has(o.id));
 const pick=free.length&&!again?free:all;setSelection(pick.map(o=>o.id));
 status(pick.length<all.length?pick.length+'개 선택 · 잠긴 개체 '+(all.length-pick.length)+'개 뺌 · Ctrl+A 한 번 더: 모두':all.length+'개 모두 선택');}
function pcKeyMore(e){if(e.altKey||document.querySelector('dialog[open]'))return false;const c=e.code;
 if(c==='KeyA'&&!e.shiftKey){e.preventDefault();pcSelectAll();return true;}
 if(c==='KeyX'&&!e.shiftKey){if(st.flowNode||!st.selected.size)return true;const n=st.selected.size;
  if(copySelectedObjects()){PC_PASTE.copyAt=performance.now();deleteObject();status(n+'개 잘라냄 · 붙일 곳에 마우스를 두고 Ctrl+V · Ctrl+Z로 되돌리기');}return true;}
 if(c==='KeyG'){e.preventDefault();const n=st.selected.size;
  if(e.shiftKey){if(selected().some(o=>o.groupId))ungroupObjects();else if(n)status('묶인 개체가 아닙니다');}
  else if(n>=2)groupObjects();else if(n)status('2개 이상 골라야 묶을 수 있습니다 · 빈 곳을 끌거나 Shift+클릭으로 여러 개 고르기');return true;}
 if(c==='BracketRight'||c==='BracketLeft'){if(!st.selected.size)return false;e.preventDefault();moveZ(c==='BracketRight'?1:-1,e.shiftKey);return true;}
 return false;}
// Exposed only for tests and scripted diagnostics, not a second editing engine.
window.Revival={""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.63.0 · 정리: 겹친 CSS 규칙·덧씌운 함수 합침(동작 그대로)';", "const BUILD_VERSION='PageCraft v12.64.0 · 끌어 여러 개 고르기·Ctrl+X/A/G·앞뒤 순서 키·그림 자동 줄이기·그룹 해제 단추 바로잡기';")
R('Jungmin Jo · PageCraft v12.63.0</span>', 'Jungmin Jo · PageCraft v12.64.0</span>')
assert html.count('pc-v12640') >= 3
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
