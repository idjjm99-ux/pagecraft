"""PageCraft v12.51.0 — UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤
기준: v12.50.0 Lite.
 1) #28 토스트: status() 메시지를 편집 화면 아래 가운데에 잠깐 띄움(완료 ✓ · 주의 ! · 안내 i). 발표 중·자동 임시저장은 띄우지 않음
 2) #31 복사 피드백: '개체 복사됨'은 ✓가 그려지는 토스트
 3) #33 툴팁: title 달린 단추에 직접 그린 말풍선(0.45초 뒤). 단축키는 글자 칩으로, title 없는 단추는 PC_KEYMAP의 act로 단축키만
 4) #01 토글 스위치: 켜기/끄기 설정 체크박스(.prop-row 바로 아래·정렬 안내선·개체 경계 표시) → 스위치 모양(CSS만)
 5) #39 세그먼트 컨트롤: 상세 설정 탭 3개를 한 틀로, 파란 바탕이 고른 탭으로 미끄러져 이동(CSS :has, JS 없음)
 6) 배치 잠금 안내: 막힌 까닭을 알려 줌(그 개체 잠김 · 겹친 잠긴 개체 → Alt+클릭 · 바깥 도형 잠김 · 안에 든 개체 잠김)
 7) 접기·펴기 0.18초 미끄럼: 발표 도구줄·간편 편집바(0.86초 설계가 덮여 바로 바뀌던 것). 움직임 줄이기 설정이면 바로
Usage: python3 -I patch/patch_v12510.py <PageCraft_v12.50.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.50.0 · 배율 화면·겹침 이름·CSS 우선순위 정리'" in html, 'needs v12.50.0'
assert 'pc-v12510' not in html, 'already patched'


# ── 1) #01 토글 스위치: 원래 체크박스 규칙 바로 옆에서 고침 ──────────────
R(".prop-row input[type=checkbox]{width:17px;min-height:auto;accent-color:#376fa3}",
  ".prop-row input[type=checkbox]{width:17px;min-height:auto;accent-color:#376fa3}"
  "/* #01 토글 스위치 (v12.51) */"
  ".prop-row>input[type=checkbox],.rv-snap-toggle input[type=checkbox],#inspector .rv-view-outline-toggle input[type=checkbox]{appearance:none;-webkit-appearance:none;position:relative;flex:none;width:34px;height:20px;min-height:0;margin:0;padding:0;border:0;border-radius:999px;background:#CBD5E1;cursor:pointer;transition:background .18s}"
  ".prop-row>input[type=checkbox]::before,.rv-snap-toggle input[type=checkbox]::before,#inspector .rv-view-outline-toggle input[type=checkbox]::before{content:'';position:absolute;top:2px;left:2px;width:16px;height:16px;border-radius:50%;background:#fff;box-shadow:0 1px 2px rgba(15,23,42,.3);transition:transform .18s}"
  ".prop-row>input[type=checkbox]:checked,.rv-snap-toggle input[type=checkbox]:checked,#inspector .rv-view-outline-toggle input[type=checkbox]:checked{background:#2563EB}"
  ".prop-row>input[type=checkbox]:checked::before,.rv-snap-toggle input[type=checkbox]:checked::before,#inspector .rv-view-outline-toggle input[type=checkbox]:checked::before{transform:translateX(14px)}"
  ".prop-row>input[type=checkbox]:focus-visible,.rv-snap-toggle input[type=checkbox]:focus-visible,#inspector .rv-view-outline-toggle input[type=checkbox]:focus-visible{outline:2px solid #317BAF;outline-offset:2px}"
  ".prop-row>input[type=checkbox]:disabled{opacity:.45;cursor:default}"
  "@media (prefers-reduced-motion:reduce){.prop-row>input[type=checkbox],.prop-row>input[type=checkbox]::before,.rv-snap-toggle input[type=checkbox],.rv-snap-toggle input[type=checkbox]::before,#inspector .rv-view-outline-toggle input[type=checkbox],#inspector .rv-view-outline-toggle input[type=checkbox]::before{transition:none}}")
R(".rv-snap-toggle input{width:16px;height:16px;flex:none;accent-color:#ae8a4f}", ".rv-snap-toggle input{flex:none}")

# ── 2) #39 세그먼트 컨트롤: v12.37 상세 설정 탭 규칙을 직접 고침 ──────────
R("""#inspectorTabs [data-inspector-tab]{font-weight:800;color:#1E293B;border:1px solid #CBD5E1;background:#fff!important;border-radius:10px}
#inspectorTabs [data-inspector-tab] small{color:#475569;font-weight:600}
#inspectorTabs [data-inspector-tab][aria-selected="true"]{background:#1D4ED8!important;border-color:#1D4ED8;color:#fff;box-shadow:0 2px 8px rgba(29,78,216,.28)}
#inspectorTabs [data-inspector-tab][aria-selected="true"] small{color:#DBEAFE}
#inspectorTabs [data-inspector-tab]:not([aria-selected="true"]):hover{border-color:#1D4ED8;background:#EFF6FF!important}""",
"""/* #39 세그먼트 컨트롤 (v12.51): 한 틀(::after) 안에서 파란 바탕(::before)이 고른 탭으로 미끄러짐 */
#inspectorTabs{position:relative;isolation:isolate;--pc-seg:2}
#inspectorTabs::after{content:'';position:absolute;z-index:-2;inset:6px 8px;border:1px solid #CBD5E1;border-radius:12px;background:#fff}
#inspectorTabs::before{content:'';position:absolute;z-index:-1;top:8px;bottom:8px;left:10px;width:calc((100% - 28px)/3);border-radius:10px;background:#1D4ED8;box-shadow:0 2px 8px rgba(29,78,216,.28);transform:translateX(calc(var(--pc-seg)*(100% + 4px)));transition:transform .24s cubic-bezier(.2,.8,.2,1)}
#inspectorTabs:has(>[data-inspector-tab]:nth-child(1)[aria-selected="true"]){--pc-seg:0}
#inspectorTabs:has(>[data-inspector-tab]:nth-child(2)[aria-selected="true"]){--pc-seg:1}
#inspectorTabs:not(:has(>[aria-selected="true"]))::before{opacity:0}
#inspectorTabs [data-inspector-tab]{font-weight:800;color:#1E293B;border:1px solid transparent;background:transparent;border-radius:10px;transition:color .2s,background .15s}
#inspectorTabs [data-inspector-tab] small{color:#475569;font-weight:600;transition:color .2s}
#inspectorTabs [data-inspector-tab][aria-selected="true"]{background:transparent;color:#fff}
#inspectorTabs [data-inspector-tab][aria-selected="true"] small{color:#DBEAFE}
#inspectorTabs [data-inspector-tab]:not([aria-selected="true"]):hover{background:#EFF6FF;color:#1D4ED8}
@media (prefers-reduced-motion:reduce){#inspectorTabs::before,#inspectorTabs [data-inspector-tab],#inspectorTabs [data-inspector-tab] small{transition:none}}""")

# ── 3) 단축키 표: 단추와 잇는 act(툴팁이 단축키를 여기서 읽음) ─────────────
R("{keys:'Ctrl+S',when:'언제나(글 편집 중 포함)',does:'HTML로 저장',where:'pcKeyEditor'}", "{keys:'Ctrl+S',when:'언제나(글 편집 중 포함)',does:'HTML로 저장',where:'pcKeyEditor',act:'saveHTML'}")
R("{keys:'Ctrl+D',when:'개체 선택',does:'복제',where:'pcKeyEditor'}", "{keys:'Ctrl+D',when:'개체 선택',does:'복제',where:'pcKeyEditor',act:'copyObject'}")
R("{keys:'Delete·Backspace',when:'개체 선택',does:'삭제',where:'pcKeyEditor'}", "{keys:'Delete·Backspace',when:'개체 선택',does:'삭제',where:'pcKeyEditor',act:'deleteObject'}")

R("doc.querySelector('#recoveryPrompt')?.remove();doc.querySelector('#draftSaveWarning')?.remove();",
  "doc.querySelector('#recoveryPrompt')?.remove();doc.querySelector('#draftSaveWarning')?.remove();"
  "doc.querySelectorAll('#pcToast,.pc-tip').forEach(e=>e.remove());doc.querySelectorAll('[data-pc-tip-title]').forEach(e=>{if(!e.hasAttribute('title'))e.setAttribute('title',e.getAttribute('data-pc-tip-title'));e.removeAttribute('data-pc-tip-title');});/*pc-v12510 토스트·툴팁은 저장 안 함*/")

# 발표 시작 = 편집 화면에서 뜬 토스트·툴팁 닫기(발표 화면 위에 남지 않게)
R("st.routeTransition=null;$('#presentation').hidden=false;renderPresentation(true);}",
  "st.routeTransition=null;$('#presentation').hidden=false;if(typeof pcToastHide==='function'){pcToastHide();pcTipHide();}/*pc-v12510*/renderPresentation(true);}")

# ── 4) #28 토스트: status()가 상태 칸과 함께 토스트도 띄움 ────────────────
R("function status(text){$('#saveStatus').textContent=text;$('#saveStatus').title=text;}",
  "function status(text){$('#saveStatus').textContent=text;$('#saveStatus').title=text;if(typeof pcToast==='function')pcToast(text);/*pc-v12510*/}")

NEW_JS = r"""// ═══ v12.51: UI 지침 #28 토스트 · #31 복사 피드백 · #33 툴팁 ═══ /*pc-v12510*/
// (상태는 var로 두고 처음 쓸 때 채움: 첫 화면 그리기가 이 코드보다 먼저 status()를 불러도 안전)
var PC_TOAST,PC_TIP;
const PC_TOAST_IC={
 ok:'<svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="8.2"/><path class="pc-draw" d="M6 10.4l2.7 2.7L14.2 7.4"/></svg>',
 warn:'<svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="8.2"/><path d="M10 5.6v5.6M10 14.1v.3"/></svg>',
 info:'<svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="8.2"/><path d="M10 9.2v5.2M10 5.9v.3"/></svg>'};
function pcToastKind(t){
 if(/실패|없습니다|못했|못합니다|먼저|하세요|불가|초과|올바르지|막혀|비어|잠금 중|잠긴|잠겨|배치 잠금:|수 없|이어야|동일해야|최대/.test(t))return 'warn';
 if(/복사됨|완료|저장됨|했습니다|었습니다|켜짐|꺼짐|열었습니다/.test(t))return 'ok';
 return 'info';}
function pcToastPlace(el){ /* 편집 화면(가운데 칸) 아래 가운데 */
 const r=document.getElementById('stageViewport')?.getBoundingClientRect();const ok=r&&r.width>80&&r.height>80;
 const cx=ok?r.left+r.width/2:innerWidth/2,bottom=ok?Math.max(12,innerHeight-r.bottom+16):24,w=ok?r.width-32:innerWidth-32;
 el.style.left=Math.round(cx)+'px';el.style.bottom=Math.round(bottom)+'px';el.style.maxWidth=Math.round(Math.max(200,Math.min(560,w)))+'px';}
function pcToast(text){ /* #28 토스트 · #31 복사 피드백 */
 text=String(text??'').trim();if(!text||/^자동 임시저장됨/.test(text))return;
 const pres=document.getElementById('presentation');if(pres&&!pres.hidden)return;
 PC_TOAST=PC_TOAST||{el:null,timer:0};let el=PC_TOAST.el;
 if(!el||!el.isConnected){el=document.createElement('div');el.id='pcToast';el.className='pc-toast';el.setAttribute('role','status');el.setAttribute('aria-live','polite');
  el.innerHTML='<span class="pc-toast-ic" aria-hidden="true"></span><span class="pc-toast-tx"></span>';document.body.appendChild(el);PC_TOAST.el=el;}
 const kind=pcToastKind(text);el.dataset.kind=kind;el.classList.toggle('pc-toast-copy',/복사됨/.test(text));
 el.querySelector('.pc-toast-ic').innerHTML=PC_TOAST_IC[kind];el.querySelector('.pc-toast-tx').textContent=text;
 pcToastPlace(el);el.classList.add('is-in');
 clearTimeout(PC_TOAST.timer);PC_TOAST.timer=setTimeout(pcToastHide,Math.min(6500,(kind==='warn'?3200:2200)+text.length*45));}
function pcToastHide(){if(!PC_TOAST)return;clearTimeout(PC_TOAST.timer);PC_TOAST.el?.classList.remove('is-in');}
/* #33 툴팁: title을 잠시 떼어(브라우저 기본 말풍선과 겹치지 않게) 직접 그리고, 떠나면 되돌림 */
function pcTipParse(title){const m=String(title||'').match(/\s*\(?((?:Ctrl|Shift|Alt)\+[^\s()]+)\)?\s*$/);return m?{text:title.slice(0,m.index).trim(),keys:m[1]}:{text:String(title||'').trim(),keys:''};}
function pcTipKeys(el){const a=el.getAttribute('data-action');if(!a)return '';const k=PC_KEYMAP.find(x=>x.act===a);return k?k.keys:'';}
function pcTipHide(){
 if(!PC_TIP)return;clearTimeout(PC_TIP.t);const el=PC_TIP.target;
 if(el&&PC_TIP.saved!=null&&!el.hasAttribute('title'))el.setAttribute('title',PC_TIP.saved);el?.removeAttribute('data-pc-tip-title');
 PC_TIP.target=null;PC_TIP.saved=null;PC_TIP.el?.classList.remove('is-in');}
function pcTipShow(el,text,keys){
 if(!el.isConnected||PC_TIP.target!==el)return;
 let tip=PC_TIP.el;if(!tip||!tip.isConnected){tip=document.createElement('div');tip.className='pc-tip';tip.setAttribute('aria-hidden','true');document.body.appendChild(tip);PC_TIP.el=tip;}
 tip.textContent='';if(text){const s=document.createElement('span');s.textContent=text;tip.appendChild(s);}
 if(keys)for(const k of String(keys).split(/\s*\/\s*/)){const b=document.createElement('kbd');b.textContent=k;tip.appendChild(b);}
 tip.style.left='0px';tip.style.top='0px';tip.classList.add('is-in');
 const r=el.getBoundingClientRect(),t=tip.getBoundingClientRect(),gap=8;
 let top=r.bottom+gap;if(top+t.height>innerHeight-6)top=r.top-gap-t.height;
 const left=Math.max(6,Math.min(innerWidth-t.width-6,r.left+r.width/2-t.width/2));
 tip.style.left=Math.round(left)+'px';tip.style.top=Math.round(Math.max(6,top))+'px';}
document.addEventListener('pointerover',e=>{
 if(e.pointerType==='touch')return;PC_TIP=PC_TIP||{el:null,t:0,target:null,saved:null};
 const el=e.target?.closest?.('[title],[data-action]');if(el===PC_TIP.target)return;pcTipHide();
 if(!el||el.closest('.rv-stage,.pc-tip,#pcToast'))return;
 const title=el.getAttribute('title')||'',km=pcTipKeys(el);if(!title.trim()&&!km)return;
 const p=pcTipParse(title);PC_TIP.target=el;if(title){PC_TIP.saved=title;el.setAttribute('data-pc-tip-title',title);el.removeAttribute('title');}
 PC_TIP.t=setTimeout(()=>pcTipShow(el,p.text,p.keys||km),450);},true);
document.addEventListener('pointerout',e=>{if(PC_TIP?.target&&!PC_TIP.target.contains(e.relatedTarget))pcTipHide();},true);
for(const ev of ['pointerdown','keydown','wheel'])document.addEventListener(ev,()=>pcTipHide(),true);
window.addEventListener('scroll',()=>{if(PC_TIP?.el?.classList.contains('is-in'))pcTipHide();},true); /* 기다리는 중의 스크롤(단추를 화면 안으로 끌어올 때)은 그대로 */window.addEventListener('blur',()=>pcTipHide());
"""
R("// Fonts may finish loading after the first layout pass.", NEW_JS + "// Fonts may finish loading after the first layout pass.")

CSS = """/* ══════ v12.51: UI 지침 #28 토스트 · #31 복사 피드백 · #33 툴팁 ══════ */
/* #28 토스트 */
.pc-toast{position:fixed;z-index:2147483000;left:50%;bottom:24px;display:flex;align-items:center;gap:9px;padding:9px 16px 9px 11px;border-radius:12px;background:#0F172A;color:#F8FAFC;font-size:13px;font-weight:600;line-height:1.4;letter-spacing:-.01em;box-shadow:0 10px 28px rgba(15,23,42,.28),0 0 0 1px rgba(255,255,255,.06) inset;pointer-events:none;opacity:0;transform:translate(-50%,10px) scale(.98);transition:opacity .18s ease,transform .22s cubic-bezier(.2,.8,.2,1);word-break:keep-all;overflow-wrap:anywhere}
.pc-toast.is-in{opacity:1;transform:translate(-50%,0) scale(1)}
.pc-toast-ic{flex:none;width:20px;height:20px;display:grid;place-items:center}
.pc-toast-ic svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.pc-toast[data-kind=ok] .pc-toast-ic{color:#4ADE80}
.pc-toast[data-kind=warn] .pc-toast-ic{color:#FBBF24}
.pc-toast[data-kind=info] .pc-toast-ic{color:#93C5FD}
/* #31 복사 피드백 · #32 성공 체크: ✓가 선을 그리듯 나타남 */
.pc-toast.is-in[data-kind=ok] .pc-draw{stroke-dasharray:14;stroke-dashoffset:14;animation:pcToastDraw .34s .08s ease-out forwards}
.pc-toast.pc-toast-copy .pc-toast-ic{color:#38BDF8}
@keyframes pcToastDraw{to{stroke-dashoffset:0}}
/* 접기·펴기 미끄럼 그림자 틀 */
.pc-morph-ghost{position:fixed;z-index:2147482000;pointer-events:none;box-sizing:border-box}
/* #33 툴팁 */
.pc-tip{position:fixed;z-index:2147483001;left:0;top:0;max-width:280px;display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px 9px;border-radius:8px;background:#1E293B;color:#F1F5F9;font-size:12px;font-weight:500;line-height:1.45;letter-spacing:-.01em;box-shadow:0 6px 18px rgba(15,23,42,.22);pointer-events:none;opacity:0;transition:opacity .12s ease;word-break:keep-all;overflow-wrap:anywhere}
.pc-tip.is-in{opacity:1}
.pc-tip kbd{font:600 11px/1 ui-monospace,SFMono-Regular,Consolas,monospace;padding:3px 6px;border-radius:5px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.18);color:#fff;white-space:nowrap}
@media (prefers-reduced-motion:reduce){.pc-toast,.pc-tip{transition:none}.pc-toast.is-in[data-kind=ok] .pc-draw{animation:none;stroke-dashoffset:0}}
"""
R("</style><script id=\"embedded-font-license\"", CSS + "</style><script id=\"embedded-font-license\"")

# ── 6) 배치 잠금 안내: 왜 막혔는지(자기 잠김 / 겹친 잠긴 개체 / 바깥 도형 잠김 / 안에 든 개체 잠김) ──
LOCK_JS = r"""function pcLockWhy(active,extra,objects,point){ /*pc-v12510 배치 잠금 안내*/
 const nm=o=>{let s=String(M.contentLabel(o)||'').replace(/\s+/g,' ').trim();if(s.length>14)s=s.slice(0,13)+'…';return '「'+(s||M.TYPE_LABEL[o.kind]||'개체')+'」';};
 const lockedBy=o=>{const seen=new Set();let n=o;while(n&&!seen.has(n.id)){if(n.locked)return n;seen.add(n.id);n=n.parentId?objects.get(n.parentId):null;}return null;};
 const self=active.find(o=>o.locked);
 if(self){
  const under=point?[...objects.values()].filter(o=>o!==self&&!o.hidden&&!o.unplaced&&point.x>=o.x&&point.x<=o.x+o.w&&point.y>=o.y&&point.y<=o.y+o.h&&!lockedBy(o)):[];
  return '배치 잠금: '+nm(self)+' 개체가 잠겨 있습니다. '+(under.length?'이 자리에 겹친 개체가 '+under.length+'개 더 있으니 Alt+클릭으로 바꿔 고르거나, 자물쇠를 푸세요.':'자물쇠를 풀어야 옮길 수 있습니다.');}
 const anc=active.map(lockedBy).find(Boolean);
 if(anc)return '배치 잠금: 이 개체를 담은 '+nm(anc)+'이(가) 잠겨 있어 함께 고정됩니다. 바깥 개체의 자물쇠를 푸세요.';
 const kids=extra.filter(o=>lockedBy(o));
 if(kids.length)return '배치 잠금: 안에 든 '+nm(kids[0])+(kids.length>1?' 외 '+(kids.length-1)+'개':'')+' 개체가 잠겨 있어 함께 옮길 수 없습니다. [겹침·순서]에서 골라 자물쇠를 푸세요.';
 return '배치 잠금 중: 먼저 자물쇠를 해제해야 이동할 수 있습니다.';}
"""
R("function startDrag(e){", LOCK_JS + "function startDrag(e){")
R("""  status('배치 잠금 중: 먼저 자물쇠를 해제해야 이동하거나 크기를 변경할 수 있습니다.');e.preventDefault();return;""",
  """  status(pcLockWhy(active,children,objects,handle?null:stagePoint(e)));e.preventDefault();return;""")
R("if(locked){status('배치 잠금 중: 먼저 자물쇠를 해제해야 이동할 수 있습니다.');return;}",
  "if(locked){const objs=new Map(current().objects.map(o=>[o.id,o])),act=selected();status(pcLockWhy(act,list.filter(o=>!act.includes(o)),objs,null));return;}")

# ── 7) 접기·펴기 0.18초 미끄럼(발표 도구줄 · 간편 편집바) ──────────────────
# 0.86초 설계가 뒤 규칙(display:none)에 덮여 바로 바뀌던 것 → 겉 틀이 0.18초에 옛 자리→새 자리로 미끄러짐(FLIP 그림자)
R("""   left .86s cubic-bezier(.22,1,.36,1),
   width .86s cubic-bezier(.22,1,.36,1),
   height .86s cubic-bezier(.22,1,.36,1),
   min-height .86s cubic-bezier(.22,1,.36,1),
   padding .86s cubic-bezier(.22,1,.36,1),
   border-radius .86s cubic-bezier(.22,1,.36,1),""",
"""   left .18s cubic-bezier(.2,.8,.2,1),
   width .18s cubic-bezier(.2,.8,.2,1),
   height .18s cubic-bezier(.2,.8,.2,1),
   min-height .18s cubic-bezier(.2,.8,.2,1),
   padding .18s cubic-bezier(.2,.8,.2,1),
   border-radius .18s cubic-bezier(.2,.8,.2,1),""")
MORPH_JS = r"""function pcMorph(surf,apply){ /*pc-v12510 접기·펴기: 겉 틀이 0.18초 미끄러짐. 움직임 줄이기 설정이면 바로*/
 const a=surf();if(!a||!document.body.animate||matchMedia('(prefers-reduced-motion: reduce)').matches){apply();return;}
 const r0=a.getBoundingClientRect(),c0=getComputedStyle(a),s0={bg:c0.backgroundColor,br:c0.borderRadius,bs:c0.boxShadow,bd:c0.border};
 apply();const b=surf();if(!b)return;const r1=b.getBoundingClientRect();
 if(!r0.width||!r1.width||(Math.abs(r0.left-r1.left)<2&&Math.abs(r0.width-r1.width)<2&&Math.abs(r0.top-r1.top)<2))return;
 const c1=getComputedStyle(b),big=r0.width*r0.height>=r1.width*r1.height?s0:{bg:c1.backgroundColor,br:c1.borderRadius,bs:c1.boxShadow,bd:c1.border};
 const g=document.createElement('div');g.className='pc-morph-ghost';g.setAttribute('aria-hidden','true');
 g.style.background=/rgba\(0, 0, 0, 0\)|transparent/.test(big.bg)?'#fff':big.bg;g.style.borderRadius=big.br;g.style.boxShadow=big.bs;g.style.border=big.bd;
 document.body.appendChild(g);const box=r=>({left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});
 const an=g.animate([{...box(r0),opacity:1,easing:'cubic-bezier(.25,.8,.25,1)'},{...box(r1),opacity:1,offset:.8},{...box(r1),opacity:0}],{duration:200,easing:'linear'});
 b.animate([{opacity:0},{opacity:0,offset:.55},{opacity:1}],{duration:200});
 const done=()=>g.remove();an.onfinish=done;an.oncancel=done;setTimeout(done,600);}
"""
R("function startDrag(e){", MORPH_JS + "function startDrag(e){")
R("case 'quickFold':st.quickCollapsed=!st.quickCollapsed;updateQuickBar();break;",
  "case 'quickFold':pcMorph(()=>$('#quickBar'),()=>{st.quickCollapsed=!st.quickCollapsed;updateQuickBar();});break;")
R("case 'presentToolbarToggle':st.presentToolbarCollapsed=!st.presentToolbarCollapsed;",
  "case 'presentToolbarToggle':pcMorph(()=>st.presentToolbarCollapsed?$('#rvPresentToolbarToggle'):$('#presentation .presentation-top'),()=>{st.presentToolbarCollapsed=!st.presentToolbarCollapsed;")
R("label.title=st.presentToolbarCollapsed?'도구 펼치기':'도구 접기';}break;case 'printDeck'",
  "label.title=st.presentToolbarCollapsed?'도구 펼치기':'도구 접기';}});break;case 'printDeck'")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.50.0 · 배율 화면·겹침 이름·CSS 우선순위 정리';", "const BUILD_VERSION='PageCraft v12.51.0 · UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤';")
R('Jungmin Jo · PageCraft v12.50.0</span>', 'Jungmin Jo · PageCraft v12.51.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
