"""PageCraft v12.51.0 — UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤
기준: v12.50.0 Lite.
 1) #28 토스트: status() 메시지를 편집 화면 아래 가운데에 잠깐 띄움(완료 ✓ · 주의 ! · 안내 i). 발표 중·자동 임시저장은 띄우지 않음
 2) #31 복사 피드백: '개체 복사됨'은 ✓가 그려지는 토스트
 3) #33 툴팁: title 달린 단추에 직접 그린 말풍선(0.45초 뒤). 단축키는 글자 칩으로, title 없는 단추는 PC_KEYMAP의 act로 단축키만
 4) #01 토글 스위치: 켜기/끄기 설정 체크박스(.prop-row 바로 아래·정렬 안내선·개체 경계 표시) → 스위치 모양(CSS만)
 5) #39 세그먼트 컨트롤: 상세 설정 탭 3개를 한 틀로, 파란 바탕이 고른 탭으로 미끄러져 이동(CSS :has, JS 없음)
 6) 배치 잠금 안내: 막힌 까닭을 알려 줌(그 개체 잠김 · 겹친 잠긴 개체 → Alt+클릭 · 바깥 도형 잠김 · 안에 든 개체 잠김)
 7) 접기·펴기 0.18초 미끄럼: 발표 도구줄·간편 편집바(0.86초 설계가 덮여 바로 바뀌던 것). 움직임 줄이기 설정이면 바로
 8) 발표 도구줄 접기 때 폭 전체 회색 띠(바탕색 0.35초 전환)가 미끄럼을 가리던 것 → 바탕색은 바로
 9) [? 사용법] 단추 노랑(#FBBF24·글자 #3B2300, 대비 9:1 이상)으로 눈에 띄게
10) 양식 수 보이기: 양식 창 분류 단추 옆 숫자(전체 = 61), 첫 안내·사용법 1단계에 '양식 61종'
11) 사용법 안내 점검: 회전·글자 맞춤·잠금 까닭/Alt+클릭·단추 설명/알림·발표자 보기 반영, '단추 설명 · 알림' 단계 추가(13→14단계)
12) 글씨체 칸 잘림: 위 도구줄 150→172(≤1499: 128→164), 상세 설정 글꼴 칸은 모든 폭에서 한 줄 다 쓰고 [적용]은 아래(1351~1398: 156, 글자 크기 54→44·투명도 100→80으로 줄 수 그대로). 그래도 긴 이름(나눔스퀘어라운드 등)은 마우스 올리면 툴팁으로 전체 이름
13) 시작 화면: 처음 받은 파일 = 편집 화면, HTML로 저장한 파일(data-pc-saved) = 발표 첫 장. 발표 [✎ 편집] 단추 강조
14) 사용법 다듬기: 1단계 양식 썸네일 6장(분류마다 1장, 3열)+'외 N종', 10단계 미디어 단추만 강조, 12단계 '실행 취소 · 다시 실행' 설명. 발표 [편집] 단추 = 문서 테마 색 + 흰 테두리·테마색 빛(노랑은 발표 화면과 안 어울림)
15) 오른쪽 탭 지금 위치 또렷하게: 안 고른 탭 흐린 회색, 고른 탭 굵게 + 파란 바탕 테두리 + 아래 작은 화살표
16) 잠금에 막히면 위 [배치 잠금]·간편 편집바 자물쇠가 노랗게 깜빡이고, 알림에 [이것만 풀기]·[이 페이지 모두 풀기]·[그대로 두기](이때만 알림 클릭 받음, 5초, Esc·알림 밖 클릭 = 닫기)
17) 간편 편집바 [더보기]·[간단히]도 0.18초 미끄럼
18) 사용법 줄바꿈: 카드 360→420px, 단어 중간 안 끊김(keep-all·pretty), 문장 단위 줄바꿈·문구 다듬기
19) 오른쪽 메뉴: 처음 펼칠 땐 잠깐 강하게(기존), 그 뒤 지금 작업 칸은 옅은 테두리·굵은 왼쪽 막대로 계속 표시
20) 팝업 오른쪽 위 ✕ 통일(항목 배치 정리·도형 선택·기호·글씨색·배치 잠금 창). 항목 배치 정리 [취소]는 흰 단추·오른쪽 끝으로 구분
21) 항목 [＋ 추가] 단추: 항목 안쪽 글자·옆 화살표·번호·바깥 라벨을 골라도 뜸(목차·타임라인·순환)
22) 설정 칸 길잡이: 탭을 가리던 말풍선 → 탭 아래 한 줄 안내 + [열기]/[펼치기] 단추
23) 간편 편집바: 편집 칸보다 넓으면 칸 폭에 맞춰 두 줄, 위치도 칸 안(오른쪽 메뉴 덮지 않음)
24) 업무 흐름도 글씨색: 선택 단계 [글씨색]·[글씨색 자동], 흐름도 전체 [글씨색 (전체)]·[모두 자동]. 기본값이면 저장 안 함
25) 고른 도형 우선(회전): 손잡이가 아래·위 도형에 가려지면 맨 위에 보이게 하고 그 자리 누르면 고른 도형이 돌아감. 쌓임 순서·위에 얹힌 글자 누르기는 그대로
26) 선명한 색 바탕(크래프톤 빨강 등) 자동 글씨색: 흰색 대비 3 이상이면 흰색 우선, 이때 어두운 받침 상자 안 씌움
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
#inspectorTabs::before{content:'';position:absolute;z-index:-1;top:8px;bottom:8px;left:10px;width:calc((100% - 28px)/3);border-radius:10px;background:linear-gradient(180deg,#2563EB,#1D4ED8);box-shadow:0 0 0 2px #BFDBFE,0 3px 10px rgba(29,78,216,.35);transform:translateX(calc(var(--pc-seg)*(100% + 4px)));transition:transform .24s cubic-bezier(.2,.8,.2,1)}
#inspectorTabs:has(>[data-inspector-tab]:nth-child(1)[aria-selected="true"]){--pc-seg:0}
#inspectorTabs:has(>[data-inspector-tab]:nth-child(2)[aria-selected="true"]){--pc-seg:1}
#inspectorTabs:not(:has(>[aria-selected="true"]))::before{opacity:0}
#inspectorTabs [data-inspector-tab]{position:relative;font-weight:700;color:#64748B;border:1px solid transparent;background:transparent;border-radius:10px;transition:color .2s,background .15s}
#inspectorTabs [data-inspector-tab] small{color:#94A3B8;font-weight:600;transition:color .2s}
#inspectorTabs [data-inspector-tab][aria-selected="true"]{background:transparent;color:#fff;font-weight:800}
#inspectorTabs [data-inspector-tab][aria-selected="true"]::after{content:'';position:absolute;left:50%;bottom:-8px;transform:translateX(-50%);border:6px solid transparent;border-bottom:0;border-top-color:#1D4ED8;pointer-events:none}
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
 el.querySelector('.pc-toast-act')?.remove();el.classList.remove('has-act');const kind=pcToastKind(text);el.dataset.kind=kind;el.classList.toggle('pc-toast-copy',/복사됨/.test(text));
 el.querySelector('.pc-toast-ic').innerHTML=PC_TOAST_IC[kind];el.querySelector('.pc-toast-tx').textContent=text;
 pcToastPlace(el);el.classList.add('is-in');
 clearTimeout(PC_TOAST.timer);PC_TOAST.timer=setTimeout(pcToastHide,Math.min(6500,(kind==='warn'?3200:2200)+text.length*45));}
function pcToastHide(){if(!PC_TOAST)return;clearTimeout(PC_TOAST.timer);PC_TOAST.el?.classList.remove('is-in','has-act');PC_TOAST.el?.querySelector('.pc-toast-act')?.remove();}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&PC_TOAST?.el?.classList.contains('has-act')){pcToastHide();e.stopImmediatePropagation();}},true);
document.addEventListener('pointerdown',e=>{const el=PC_TOAST?.el;if(el?.classList.contains('has-act')&&!el.contains(e.target))pcToastHide();},true);
function pcToastActions(list){const el=PC_TOAST?.el;if(!el||!el.classList.contains('is-in'))return;el.querySelector('.pc-toast-act')?.remove();
 const box=document.createElement('span');box.className='pc-toast-act';
 for(const a of list){const b=document.createElement('button');b.type='button';b.textContent=a.label;if(a.quiet)b.className='pc-toast-quiet';b.addEventListener('click',ev=>{ev.stopPropagation();pcToastHide();a.fn();});box.append(b);}
 el.append(box);el.classList.add('has-act');pcToastPlace(el);
 const arm=ms=>{clearTimeout(PC_TOAST.timer);PC_TOAST.timer=setTimeout(pcToastHide,ms);};arm(5000);
 el.onpointerenter=()=>clearTimeout(PC_TOAST.timer);el.onpointerleave=()=>{if(el.classList.contains('has-act'))arm(2500);};}
/* 간편 편집바: 뒤에 붙는 단추([＋ 항목 추가]·[더보기] 등)로 폭이 늘어도 편집 칸 안에(오른쪽 메뉴 안 덮음). 다른 afterQuickBar 뒤에 등록 */
EXT.on('afterQuickBar',()=>{const bar=document.getElementById('quickBar'),v=document.getElementById('stageViewport');if(!bar||bar.hidden||!v)return;
 const vr=v.getBoundingClientRect(),avail=Math.floor(vr.width-18);const had=bar.classList.contains('pc-qb-fit');bar.style.removeProperty('width');if(had)bar.classList.remove('pc-qb-fit','rv-qb-wrap');
 const h0=bar.offsetHeight;if(bar.getBoundingClientRect().width>avail){bar.style.setProperty('width',avail+'px','important');bar.classList.add('pc-qb-fit','rv-qb-wrap');
  const dh=bar.offsetHeight-h0,T=parseFloat(bar.style.top);if(dh>0&&Number.isFinite(T))bar.style.top=Math.round(Math.max(65,T-dh))+'px';} /* 두 줄로 늘어난 만큼 위로: 고른 개체 안 가림 */
 const r=bar.getBoundingClientRect();let L=parseFloat(bar.style.left);if(!Number.isFinite(L))return;
 if(r.right>vr.right-9)L-=r.right-(vr.right-9);if(L<vr.left+5)L=vr.left+5;if(Math.abs(L-(parseFloat(bar.style.left)||0))>.5)bar.style.left=Math.round(L)+'px';});
/* 고른 도형 우선(회전): 손잡이가 다른 도형에 가려지면 맨 위에 같은 모양(보기 전용)을 띄우고, 그 자리를 누르면 고른 도형이 돌아감. 쌓임 순서는 그대로 */
function pcRotGhost(){const host=document.getElementById('stageHost'),stage=host?.querySelector('.rv-stage');host?.querySelectorAll('.pc-rot-ghost').forEach(g=>g.remove());
 const h=host?.querySelector('.rv-object.rv-selected .pc-rot-handle');if(!h||!stage||document.documentElement.classList.contains('pc-rotating'))return;
 const r=h.getBoundingClientRect();if(!r.width)return;const c=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(!c||c===h||h.contains(c))return;
 const sr=stage.getBoundingClientRect(),k=sr.width/(stage.offsetWidth||1),g=h.cloneNode(true);g.classList.add('pc-rot-ghost');g.removeAttribute('title');
 Object.assign(g.style,{left:((r.left-sr.left)/k)+'px',top:((r.top-sr.top)/k)+'px',width:(r.width/k)+'px',height:(r.height/k)+'px',bottom:'auto'});stage.append(g);}
window.addEventListener('pointerdown',e=>{if(e.button!==0||e.shiftKey||e.ctrlKey||e.metaKey||e.altKey||e.target.closest?.('.pc-rot-handle:not(.pc-rot-ghost)'))return;
 const h=document.querySelector('#stageHost .rv-object.rv-selected .pc-rot-handle');if(!h)return;const r=h.getBoundingClientRect();
 if(e.clientX<r.left-2||e.clientX>r.right+2||e.clientY<r.top-2||e.clientY>r.bottom+2)return;e.preventDefault();e.stopImmediatePropagation();
 h.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true,composed:true,clientX:e.clientX,clientY:e.clientY,screenX:e.screenX,screenY:e.screenY,button:0,buttons:1,pointerId:e.pointerId,pointerType:e.pointerType,isPrimary:e.isPrimary}));},true);
EXT.on('afterMark',()=>requestAnimationFrame(pcRotGhost));EXT.on('afterQuickBar',()=>requestAnimationFrame(pcRotGhost));window.addEventListener('pointerup',()=>setTimeout(pcRotGhost,30),true);window.addEventListener('resize',()=>requestAnimationFrame(pcRotGhost));
/* 오른쪽 메뉴: 처음 펼칠 땐 잠깐 강하게(pc-just-opened, 기존), 그 뒤엔 지금 작업 칸을 은은하게 계속 표시 */
var PC_SEC_ON='';
function pcSecMark(){const ins=document.getElementById('inspector');if(!ins)return;for(const d of ins.querySelectorAll('details.accordion.pc-sec-on'))if(d.dataset.accordion!==PC_SEC_ON||!d.open)d.classList.remove('pc-sec-on');
 if(!PC_SEC_ON)return;const d=ins.querySelector('details.accordion[data-accordion="'+CSS.escape(PC_SEC_ON)+'"]');if(d&&d.open&&!d.classList.contains('pc-sec-on'))d.classList.add('pc-sec-on');}
{const ins=document.getElementById('inspector');if(ins){
 ins.addEventListener('click',e=>{const sm=e.target.closest?.('details.accordion>summary');if(!sm)return;const d=sm.parentElement;setTimeout(()=>{if(d.open)PC_SEC_ON=d.dataset.accordion||'';else if(PC_SEC_ON===d.dataset.accordion)PC_SEC_ON='';pcSecMark();},0);},true); /* 사람이 누른 칸만(다시 그릴 때 열리는 칸은 무시) */
 const pick=e=>{const d=e.target.closest?.('details.accordion');if(d&&d.open&&d.dataset.accordion&&e.target.closest('.accordion-body')){PC_SEC_ON=d.dataset.accordion;pcSecMark();}};
 ins.addEventListener('pointerdown',pick,true);ins.addEventListener('focusin',pick,true);
 new MutationObserver(()=>pcSecMark()).observe(ins,{childList:true,subtree:true});}}
/* #33 툴팁: title을 잠시 떼어(브라우저 기본 말풍선과 겹치지 않게) 직접 그리고, 떠나면 되돌림 */
function pcTipParse(title){const m=String(title||'').match(/\s*\(?((?:Ctrl|Shift|Alt)\+[^\s()]+)\)?\s*$/);return m?{text:title.slice(0,m.index).trim(),keys:m[1]}:{text:String(title||'').trim(),keys:''};}
function pcSelCut(el){ /* 잘린 선택 칸: 고른 항목 전체 이름 */const t=el.options?.[el.selectedIndex]?.text||'';if(!t)return '';const cs=getComputedStyle(el),c=(pcSelCut.c=pcSelCut.c||document.createElement('canvas').getContext('2d'));c.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;return c.measureText(t).width>el.clientWidth-(parseFloat(cs.paddingLeft)||0)-26?t:'';}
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
 const el=e.target?.closest?.('[title],[data-action],select');if(el===PC_TIP.target)return;pcTipHide();
 if(!el||el.closest('.rv-stage,.pc-tip,#pcToast'))return;
 const own=el.getAttribute('title')||'',km=pcTipKeys(el),cut=el.tagName==='SELECT'?pcSelCut(el):'';if(!own.trim()&&!km&&!cut)return;const title=own;
 const p=pcTipParse(title);PC_TIP.target=el;if(title){PC_TIP.saved=title;el.setAttribute('data-pc-tip-title',title);el.removeAttribute('title');}
 PC_TIP.t=setTimeout(()=>pcTipShow(el,cut?(p.text?p.text+' · ':'')+cut:p.text,p.keys||km),450);},true);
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
/* 잠금 알림 단추: 이때만 클릭 받음 */
.pc-toast.has-act{pointer-events:auto;display:grid;grid-template-columns:auto minmax(0,1fr);align-items:start;row-gap:9px}
.pc-toast-act{grid-column:2;display:flex;flex-wrap:wrap;gap:6px}
.pc-toast-act button{border:0;border-radius:8px;padding:6px 11px;font:700 12.5px/1.2 inherit;font-family:inherit;cursor:pointer;background:#FBBF24;color:#3B2300}
.pc-toast-act button+button{background:rgba(255,255,255,.14);color:#F8FAFC;box-shadow:inset 0 0 0 1px rgba(255,255,255,.25)}
.pc-toast-act button.pc-toast-quiet{background:transparent;box-shadow:none;color:#CBD5E1;text-decoration:underline;text-underline-offset:3px}
.pc-toast-act button:hover{filter:brightness(1.08)}
.pc-toast-act button:focus-visible{outline:2px solid #FDE68A;outline-offset:2px}
/* 잠금에 막힘: 위 [배치 잠금]·간편 편집바 자물쇠 깜빡임 */
.pc-lock-flash{animation:pcLockFlash .8s ease-out 3;border-radius:9px}
@keyframes pcLockFlash{0%,100%{box-shadow:0 0 0 0 rgba(245,158,11,0)}35%{box-shadow:0 0 0 4px rgba(245,158,11,.85),0 0 14px rgba(245,158,11,.55)}}
/* #31 복사 피드백 · #32 성공 체크: ✓가 선을 그리듯 나타남 */
.pc-toast.is-in[data-kind=ok] .pc-draw{stroke-dasharray:14;stroke-dashoffset:14;animation:pcToastDraw .34s .08s ease-out forwards}
.pc-toast.pc-toast-copy .pc-toast-ic{color:#38BDF8}
@keyframes pcToastDraw{to{stroke-dashoffset:0}}
/* 양식 수(분류 단추 옆) · 첫 안내 양식 수 · 사용법 1단계 썸네일 */
.rv-guide-card .pc-guide-tpls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin:10px 0 2px}
.rv-guide-card .pc-guide-tpl-art{position:relative;aspect-ratio:1120/790;overflow:hidden;contain:paint;border:1px solid #E2E8F0;border-radius:6px;background:#fff}
.rv-guide-card .pc-guide-tpl-art>.rv-stage{position:absolute;top:0;left:0;transform:scale(var(--s,.07));transform-origin:left top;pointer-events:none}
.rv-guide-card .pc-guide-tpl-more{grid-column:1/-1;text-align:right;font-size:11.5px;color:#64748B}
#templateCategories [data-category] .pc-cat-n{margin-left:5px;font-size:10.5px;font-weight:700;opacity:.7}
.rv-guide-card .pc-guide-tpl{margin-top:-2px;padding:7px 10px;border-radius:8px;background:#FEF3C7;color:#78350F;font-size:13px}
/* 팝업 오른쪽 위 ✕ */
.pc-x{position:absolute;top:8px;right:8px;z-index:5;width:28px;height:28px;display:grid;place-items:center;padding:0;border:0;border-radius:50%;background:#F1F5F9;color:#334155;font:700 14px/1 system-ui,sans-serif;cursor:pointer}
.pc-x:hover{background:#E2E8F0;color:#0F172A}
.pc-x:focus-visible{outline:2px solid #2563EB;outline-offset:2px}
/* 간편 편집바가 편집 칸보다 넓으면 칸 폭에 맞춰 두 줄 */
#quickBar.pc-qb-fit .quick-payload{flex-wrap:wrap;row-gap:4px;flex:1 1 0;min-width:0}
#quickBar.pc-qb-fit .quick-payload>*{flex-shrink:0}
#quickBar.pc-qb-fit{align-items:flex-start}
/* 설정 칸 길잡이: 탭 아래 한 줄 */
.pc-cue-bar{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;margin:6px 10px 2px;padding:7px 8px 7px 11px;border:1px solid #BFDBFE;border-radius:9px;background:#EFF6FF;color:#1E3A8A;font-size:12.5px;line-height:1.35;word-break:keep-all}
.pc-cue-bar b{font-weight:800}
.pc-cue-bar button{flex:none;border:0;border-radius:7px;padding:5px 10px;background:#1D4ED8;color:#fff;font:700 12px/1.2 inherit;font-family:inherit;cursor:pointer}
.pc-cue-bar button:hover{background:#1E40AF}
/* 가려진 회전 손잡이 대신 보이는 것(누름은 아래 진짜 손잡이로 넘김) */
#stageHost .pc-rot-handle.pc-rot-ghost{z-index:9500;pointer-events:none}
html.pc-rotating #stageHost .pc-rot-ghost{display:none}
/* 오른쪽 메뉴: 지금 작업 칸 은은하게 */
#inspector details.accordion.pc-sec-on{box-shadow:0 0 0 2px color-mix(in srgb,var(--pc-acc,#2563eb) 28%,transparent);border-radius:10px}
#inspector details.accordion.pc-sec-on>summary{box-shadow:inset 6px 0 0 var(--acc)}
/* 접기·펴기 미끄럼 그림자 틀 */
.pc-morph-ghost{position:fixed;z-index:2147482000;pointer-events:none;box-sizing:border-box}
/* #33 툴팁 */
.pc-tip{position:fixed;z-index:2147483001;left:0;top:0;max-width:280px;display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px 9px;border-radius:8px;background:#1E293B;color:#F1F5F9;font-size:12px;font-weight:500;line-height:1.45;letter-spacing:-.01em;box-shadow:0 6px 18px rgba(15,23,42,.22);pointer-events:none;opacity:0;transition:opacity .12s ease;word-break:keep-all;overflow-wrap:anywhere}
.pc-tip.is-in{opacity:1}
.pc-tip kbd{font:600 11px/1 ui-monospace,SFMono-Regular,Consolas,monospace;padding:3px 6px;border-radius:5px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.18);color:#fff;white-space:nowrap}
@media (prefers-reduced-motion:reduce){.pc-lock-flash{animation:none;outline:3px solid #F59E0B;outline-offset:2px}.pc-toast,.pc-tip{transition:none}.pc-toast.is-in[data-kind=ok] .pc-draw{animation:none;stroke-dashoffset:0}}
"""
R("</style><script id=\"embedded-font-license\"", CSS + "</style><script id=\"embedded-font-license\"")

# ── 6) 배치 잠금 안내: 왜 막혔는지(자기 잠김 / 겹친 잠긴 개체 / 바깥 도형 잠김 / 안에 든 개체 잠김) ──
LOCK_JS = r"""var PC_LOCK_LAST=[];
function pcLockOffer(){ /*pc-v12510 잠금에 막힘: 위 [배치 잠금]·간편 편집바 자물쇠 깜빡임 + 알림에서 [이것만 풀기]/[이 페이지 모두 풀기]*/
 for(const el of [document.querySelector('.ribbon [data-action=pageLockMenu]'),document.querySelector('#quickBar [data-action=locked]')]){if(!el||!el.offsetParent)continue;clearTimeout(el._pcFlashT);el.classList.remove('pc-lock-flash');void el.offsetWidth;el.classList.add('pc-lock-flash');el._pcFlashT=setTimeout(()=>el.classList.remove('pc-lock-flash'),2600);}
 const ids=[...PC_LOCK_LAST];if(!ids.length||typeof pcToastActions!=='function')return;
 pcToastActions([
  {label:ids.length>1?'이 '+ids.length+'개만 풀기':'이것만 풀기',fn:()=>{const os=ids.map(id=>current().objects.find(o=>o.id===id)).filter(o=>o&&o.locked);if(!os.length)return;mutate(()=>{for(const o of os)o.locked=false;});status('잠금 해제 · '+os.length+'개 (Ctrl+Z로 되돌리기)');}},
  {label:'이 페이지 모두 풀기',fn:()=>{const b=document.createElement('button');b.type='button';b.hidden=true;b.dataset.action='pageUnlockMovables';document.body.append(b);b.click();b.remove();}},
  {label:'그대로 두기',quiet:1,fn:()=>{}}]);}
function pcLockWhy(active,extra,objects,point){ /*pc-v12510 배치 잠금 안내*/
 const nm=o=>{let s=String(M.contentLabel(o)||'').replace(/\s+/g,' ').trim();if(s.length>14)s=s.slice(0,13)+'…';return '「'+(s||M.TYPE_LABEL[o.kind]||'개체')+'」';};
 const lockedBy=o=>{const seen=new Set();let n=o;while(n&&!seen.has(n.id)){if(n.locked)return n;seen.add(n.id);n=n.parentId?objects.get(n.parentId):null;}return null;};
 const self=active.find(o=>o.locked);PC_LOCK_LAST=[];
 if(self){PC_LOCK_LAST=[self.id];
  const under=point?[...objects.values()].filter(o=>o!==self&&!o.hidden&&!o.unplaced&&point.x>=o.x&&point.x<=o.x+o.w&&point.y>=o.y&&point.y<=o.y+o.h&&!lockedBy(o)):[];
  return '배치 잠금: '+nm(self)+' 개체가 잠겨 있습니다. '+(under.length?'이 자리에 겹친 개체가 '+under.length+'개 더 있으니 Alt+클릭으로 바꿔 고르거나, 자물쇠를 푸세요.':'자물쇠를 풀어야 옮길 수 있습니다.');}
 const anc=active.map(lockedBy).find(Boolean);
 if(anc){PC_LOCK_LAST=[anc.id];return '배치 잠금: 이 개체를 담은 '+nm(anc)+'이(가) 잠겨 있어 함께 고정됩니다. 바깥 개체의 자물쇠를 푸세요.';}
 const kids=extra.filter(o=>lockedBy(o));
 if(kids.length){PC_LOCK_LAST=kids.map(o=>o.id);return '배치 잠금: 안에 든 '+nm(kids[0])+(kids.length>1?' 외 '+(kids.length-1)+'개':'')+' 개체가 잠겨 있어 함께 옮길 수 없습니다. [겹침·순서]에서 골라 자물쇠를 푸세요.';}
 return '배치 잠금 중: 먼저 자물쇠를 해제해야 이동할 수 있습니다.';}
"""
R("function startDrag(e){", LOCK_JS + "function startDrag(e){")
R("""  status('배치 잠금 중: 먼저 자물쇠를 해제해야 이동하거나 크기를 변경할 수 있습니다.');e.preventDefault();return;""",
  """  status(pcLockWhy(active,children,objects,handle?null:stagePoint(e)));pcLockOffer();e.preventDefault();return;""")
R("if(locked){status('배치 잠금 중: 먼저 자물쇠를 해제해야 이동할 수 있습니다.');return;}",
  "if(locked){const objs=new Map(current().objects.map(o=>[o.id,o])),act=selected();status(pcLockWhy(act,list.filter(o=>!act.includes(o)),objs,null));pcLockOffer();return;}")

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

# ── 8) 발표 도구줄 접기: 폭 전체 회색 띠가 0.35초 흐려지며 미끄럼을 가리던 것 → 바탕색은 바로 바뀌고 그림자 틀만 움직임 ──
R("""   background-color .35s ease,
   border-color .35s ease;
 will-change:left,width;""", """   background-color 0s,
   border-color 0s;
 will-change:left,width;""")

# ── 9) [? 사용법] 단추: 파랑(다른 단추와 같은 색) → 노랑(눈에 띄게, 글자 대비 9:1 이상) ──
R(".header-actions .rv-guide-btn{background:#1D4ED8!important;border:1px solid #1D4ED8!important;border-style:solid!important;color:#fff!important;font-weight:800!important;box-shadow:0 2px 8px rgba(29,78,216,.35)}",
  ".header-actions .rv-guide-btn{background:#FBBF24!important;border:1px solid #F59E0B!important;border-style:solid!important;color:#3B2300!important;font-weight:800!important;box-shadow:0 2px 10px rgba(245,158,11,.45)}")
R(".header-actions .rv-guide-btn:hover{background:#1E40AF!important;border-color:#1E40AF!important}",
  ".header-actions .rv-guide-btn:hover{background:#F59E0B!important;border-color:#D97706!important}")
R("@keyframes pc-pulse{0%,100%{box-shadow:0 0 0 0 rgba(29,78,216,.55)}50%{box-shadow:0 0 0 7px rgba(29,78,216,0)}}",
  "@keyframes pc-pulse{0%,100%{box-shadow:0 0 0 0 rgba(245,158,11,.6)}50%{box-shadow:0 0 0 7px rgba(245,158,11,0)}}")
R("@media(prefers-reduced-motion:reduce){.header-actions .rv-guide-btn.pc-pulse{animation:none;outline:3px solid #93C5FD}}",
  "@media(prefers-reduced-motion:reduce){.header-actions .rv-guide-btn.pc-pulse{animation:none;outline:3px solid #FCD34D}}")

# ── 10) 양식 개수 보이기: 양식 창 분류 단추 옆 숫자 · 사용법 안내 ──
R("categoryBar.innerHTML=cats.map(c=>`<button data-category=\"${V.esc(c)}\" class=\"${c===st.category?'active':''}\">${V.esc(c)}</button>`).join('');",
  "categoryBar.innerHTML=cats.map(c=>`<button data-category=\"${V.esc(c)}\" class=\"${c===st.category?'active':''}\">${V.esc(c)}${/\\d+종$/.test(c)?'':`<small class=\"pc-cat-n\">${c==='전체'?pcTplCount():CATALOG.filter(x=>x.category===c).length}</small>`}</button>`).join('');/*pc-v12510 양식 수*/")
R("function renderTemplateChooser(opts={}){",
  "function pcTplCount(){try{return CATALOG.filter(x=>x.category!=='기존 테마 예시 · 6종').length;}catch(e){return 0;}} /*pc-v12510 양식 창 '전체'와 같은 수*/\nfunction renderTemplateChooser(opts={}){")

# ── 11) 사용법 안내 다시 점검: 새 기능(양식 수·회전·글자 맞춤·Alt+클릭·툴팁·알림·접기·발표자 보기) ──
R("{target:'.ribbon [data-action=addPage]',extra:['.ribbon [data-action=template]'],title:'양식으로 페이지 추가',body:'<b>페이지 추가</b>에서 양식을 골라 새 장을 만듭니다. <b>양식 변경</b>은 지금 장의 모양만 바꿉니다.',ex:'여러 장을 골라 한 번에 추가할 수 있어요'}",
  "{target:'.ribbon [data-action=addPage]',extra:['.ribbon [data-action=template]'],title:'양식으로 페이지 추가',body:'<b>페이지 추가</b>에서 양식 <b>{N}종</b> 중 골라 새 장을 만듭니다. <b>양식 변경</b>은 지금 장의 모양만 바꿉니다.',thumbs:1,ex:'여러 장을 골라 한 번에 추가 · 분류 옆 숫자 = 양식 수'}")
R("ex:'내 글꼴 추가: 상세 설정 › 페이지 설정 › ＋ 내 글꼴'}",
  "ex:'글자 맞춤 Ctrl+L·E·R · 내 글꼴: 상세 설정 › 페이지 설정 › ＋ 내 글꼴'}")
R("title:'도형',body:'네모·원·화살표·글상자를 넣습니다. <b>끌어서</b> 옮기고 <b>모서리</b>로 크기를 바꿉니다.',ex:'방향키 = 1칸 · Shift+방향키 = 10칸 이동'}",
  "title:'도형',body:'네모·원·화살표·글상자를 넣습니다. <b>끌어서</b> 옮기고 <b>모서리</b>로 크기, <b>위쪽 동그란 손잡이</b>로 돌립니다.',ex:'방향키 1칸 · Shift+방향키 10칸 · 돌릴 때 Shift = 15° 단위'}")
R("title:'배치 잠금',body:'잠그면 실수로 끌어도 <b>움직이지 않습니다.</b> 누르면 작은 창에서 <b>모두 풀기 · 모두 잠그기</b>. 숫자 = 잠긴 개수.',ex:'양식 개체가 안 움직이면 여기서 풀기'}",
  "title:'배치 잠금',body:'잠그면 실수로 끌어도 <b>움직이지 않습니다.</b> 누르면 작은 창에서 <b>모두 풀기 · 모두 잠그기</b>. 숫자 = 잠긴 개수. 안 움직이면 <b>왜 막혔는지</b> 알림으로 알려 줍니다.',ex:'잠긴 개체가 위에 겹쳐 안 잡히면 Alt+클릭으로 아래 개체 고르기'}")
R("{target:'#pcSaveMenu .pc-save-toggle',title:'저장 · PDF',",
  "{target:'.ribbon [data-action=undo]',extra:['.ribbon [data-action=redo]'],title:'실행 취소 · 다시 실행',body:'잘못 고쳤으면 <b>실행 취소</b>(Ctrl+Z), 되살리려면 <b>다시 실행</b>(Ctrl+Y). 복사·저장 같은 결과는 화면 아래 <b>알림</b>으로 잠깐 보입니다.',ex:'단추에 마우스를 올리면 설명과 단축키가 떠요'},\n {target:'#pcSaveMenu .pc-save-toggle',title:'저장 · PDF',")
R("title:'발표하기',body:'<b>▶ 발표</b>를 누르면 전체 화면으로 시작합니다.',ex:'→ 다음 · ← 이전 · Esc 끝내기'}",
  "title:'발표하기',body:'<b>▶ 발표</b>를 누르면 전체 화면으로 시작합니다. 위 도구줄의 <b>발표자 보기</b>를 누르면 새 창에 메모·다음 장·시간이 나옵니다.',ex:'→ 다음 · ← 이전 · Esc 끝내기 · 도구줄 [접기]로 숨기기'}")
R(" <h3>${s.title}</h3><p>${s.body}</p>${s.ex?`<div class=\"rv-guide-ex\">${s.ex}</div>`:''}",
  " <h3>${s.title}</h3><p>${s.body.replace('{N}',pcTplCount()||'여러')}</p>${s.ex?`<div class=\"rv-guide-ex\">${s.ex}</div>`:''}")
R("<h3>처음 오셨네요!</h3><p>버튼을 하나씩 짚으며 <b>1~2분</b> 동안 사용법을 보여 드릴까요?</p>",
  "<h3>처음 오셨네요!</h3><p>버튼을 하나씩 짚으며 <b>1~2분</b> 동안 사용법을 보여 드릴까요?</p>${pcTplCount()?`<p class=\"pc-guide-tpl\">양식 <b>${pcTplCount()}종</b>에서 골라 바로 만들 수 있어요</p>`:''}")

# ── 12) 글씨체 칸 잘림: '프리텐다드 · 발표 표준'(156px 필요)이 150·128·134px 칸에서 잘리던 것 ──
R("#app .ribbon .ribbon-format select#fontFamily{width:150px}", "#app .ribbon .ribbon-format select#fontFamily{width:172px}")
R("@media(max-width:1499px){#app .ribbon .ribbon-format select#fontFamily{width:128px}#app .ribbon .rv-stroke-width select{max-width:68px}#app .ribbon .opacity-control{width:100px;min-width:100px}}",
  "@media(max-width:1499px){#app .ribbon .ribbon-format select#fontFamily{width:164px}#app .ribbon .rv-stroke-width select{max-width:68px}#app .ribbon .opacity-control{width:100px;min-width:100px}}")
R("#app .ribbon .ribbon-format input#fontSize{width:54px}\n",
  "#app .ribbon .ribbon-format input#fontSize{width:54px}\n"
  "@media(min-width:1351px) and (max-width:1398px){#app .ribbon .ribbon-format select#fontFamily{width:156px}#app .ribbon .ribbon-format input#fontSize{width:44px}#app .ribbon .opacity-control{width:80px;min-width:80px}}/* v12.51 1366 등: 도구줄 둘째 줄 여유 21px → 글자 크기·투명도 칸을 줄여 글꼴 이름 자리, 줄 수 그대로 */\n")
# 상세 설정 글꼴: 모든 폭에서 칸 한 줄 + [적용] 단추는 오른쪽 아래(≤1350 배치를 기본으로)
R(".scope-fonts{display:grid;grid-template-columns:1fr auto;gap:6px;align-items:center;margin-top:12px}", ".scope-fonts{display:grid;grid-template-columns:minmax(0,1fr);gap:4px 0;align-items:center;margin-top:12px}")
R(".scope-fonts>.inspect-button{white-space:nowrap;margin-top:13px}", ".scope-fonts>.inspect-button{white-space:nowrap;margin-top:0;justify-self:end}")
R(""" .scope-fonts{grid-template-columns:minmax(0,1fr);gap:4px 0}
 .scope-fonts>.inspect-button{margin-top:0;justify-self:end}
}""", "}")

# ── 13) 시작 화면: 처음 받은 파일 = 편집 화면(사용법 안내 바로), 내가 HTML로 저장한 파일 = 발표 첫 장(받는 사람은 보는 사람) ──
# 저장할 때 #revival-project 에 data-pc-saved="1" 표시(프로젝트 데이터는 그대로). 표시 없는 파일 = 배포본
R("projectNode.textContent=JSON.stringify(project).replace(/</g,'\\\\u003c');",
  "projectNode.textContent=JSON.stringify(project).replace(/</g,'\\\\u003c');projectNode.setAttribute('data-pc-saved','1');/*pc-v12510 저장본 표시 → 발표 첫 장으로 시작*/")
R("renderAll(); startPresentation(st.project.pages[0].id); // Always launch directly into the first presentation slide.",
  "renderAll(); if(document.getElementById('revival-project')?.dataset.pcSaved==='1')startPresentation(st.project.pages[0].id); /*pc-v12510 저장본은 발표 첫 장, 처음 받은 파일은 편집 화면*/")
# 발표 첫 장의 [✎ 편집] 단추: 연한 파랑 → 진한 파랑(눈에 띄게)
R("#presentation .presentation-top .presentation-actions .presentation-edit-btn{background:#dcebf9!important;border-color:#b8d0e6!important;color:#1b4e74!important}",
  "#presentation .presentation-top .presentation-actions .presentation-edit-btn{background:var(--rv-present-accent,#344FCE)!important;border-color:var(--rv-present-accent,#344FCE)!important;color:#fff!important;font-weight:800;box-shadow:0 0 0 2px #fff,0 0 0 4px var(--rv-present-accent,#344FCE),0 4px 14px color-mix(in srgb,var(--rv-present-accent,#344FCE) 50%,transparent)}")

# ── 14) 사용법 다듬기: 1단계 양식 썸네일 · 10단계 미디어 단추만 강조 · 12단계 실행 취소 설명 ──
R("{target:'.ribbon [data-action=media]',extra:['.header-actions [data-action=previewCurrentVideo]'],title:'영상',",
  "{target:'.ribbon [data-action=media]',title:'영상',")
R(" <h3>${s.title}</h3><p>${s.body.replace('{N}',pcTplCount()||'여러')}</p>${s.ex?`<div class=\"rv-guide-ex\">${s.ex}</div>`:''}",
  " <h3>${s.title}</h3><p>${s.body.replace('{N}',pcTplCount()||'여러')}</p>${s.thumbs?'<div class=\"pc-guide-tpls\"></div>':''}${s.ex?`<div class=\"rv-guide-ex\">${s.ex}</div>`:''}")
R("function guideCard(html){const root=document.querySelector('.rv-guide');if(!root)return;root.querySelector('.rv-guide-card').innerHTML=html;",
  "function pcGuideThumbs(box){ /*pc-v12510 사용법 1단계: 분류마다 한 장씩 양식 썸네일(양식 창과 같은 그리기)*/\n try{const seen=new Set(),pick=[];for(const t of CATALOG){if(t.category==='기존 테마 예시 · 6종'||t.category==='기본'||seen.has(t.category))continue;seen.add(t.category);pick.push(t);if(pick.length>=6)break;}\n  const base=PALETTES.find(q=>q.id===current().themeId)||PALETTES[0];\n  for(const t of pick){const a=document.createElement('div');a.className='pc-guide-tpl-art';a.title=t.name;const pg=M.createPage(t,PALETTES.find(q=>q.id===t.recommendedThemeId)||base,0);applyRecommendedFonts(pg);a.append(V.renderPage(pg,CATALOG,PALETTES,'thumb'));box.append(a);}\n  const more=pcTplCount()-pick.length;if(more>0){const m=document.createElement('div');m.className='pc-guide-tpl-more';m.textContent='외 '+more+'종';box.append(m);}\n  requestAnimationFrame(()=>box.querySelectorAll('.pc-guide-tpl-art').forEach(a=>a.style.setProperty('--s',String(a.clientWidth/1120))));\n }catch(e){box.remove();}}\nfunction guideCard(html){const root=document.querySelector('.rv-guide');if(!root)return;root.querySelector('.rv-guide-card').innerHTML=html;{const tb=root.querySelector('.pc-guide-tpls');if(tb)pcGuideThumbs(tb);}")

# ── 17) 간편 편집바 [더보기]·[간단히]도 0.18초 미끄럼 ──
R("e.stopImmediatePropagation();e.preventDefault();st.qbMore=!st.qbMore;pxStore.set('pc-qb-more',st.qbMore?'1':'0');updateQuickBar();},true);",
  "e.stopImmediatePropagation();e.preventDefault();pcMorph(()=>$('#quickBar'),()=>{st.qbMore=!st.qbMore;pxStore.set('pc-qb-more',st.qbMore?'1':'0');updateQuickBar();});},true);/*pc-v12510*/")

# ── 18) 사용법 줄바꿈: 카드 360→420px, 한국어 단어 중간에서 안 끊김(keep-all), 문장 단위 줄바꿈 ──
R(".rv-guide-card{width:min(360px,92vw);", ".rv-guide-card{width:min(420px,92vw);")
R(".rv-guide-card p{font-size:14px!important;line-height:1.6!important;color:#22384E!important;margin:0 0 10px!important}",
  ".rv-guide-card p{font-size:14px!important;line-height:1.6!important;color:#22384E!important;margin:0 0 10px!important;word-break:keep-all;text-wrap:pretty}")
R(".rv-guide-ex{border-left:3px solid #4a8ad0;padding:7px 9px;border-radius:0 7px 7px 0;}", ".rv-guide-ex{border-left:3px solid #4a8ad0;padding:7px 9px;border-radius:0 7px 7px 0;word-break:keep-all;text-wrap:pretty}")
R("body:'<b>페이지 추가</b>에서 양식 <b>{N}종</b> 중 골라 새 장을 만듭니다. <b>양식 변경</b>은 지금 장의 모양만 바꿉니다.'",
  "body:'<b>페이지 추가</b>에서 양식 <b>{N}종</b> 중 골라 새 장을 만듭니다.<br><b>양식 변경</b>은 지금 장의 모양만 바꿉니다.'")
R("body:'글자를 <b>두 번 클릭</b>해 고치고, 이 줄에서 <b>글꼴·굵게·밑줄·글씨색</b>을 바꿉니다.',ex:'글자 맞춤 Ctrl+L·E·R · 내 글꼴: 상세 설정 › 페이지 설정 › ＋ 내 글꼴'",
  "body:'글자를 <b>두 번 클릭</b>해 고칩니다.<br>이 줄에서 <b>글꼴·굵게·밑줄·글씨색</b>을 바꿉니다.',ex:'글자 맞춤 Ctrl+L·E·R · 내 글꼴: 페이지 설정 › ＋ 내 글꼴'")
R("body:'두 색이 자연스럽게 이어지는 색을 칠합니다. 개체나 페이지를 고른 뒤 누르세요.'",
  "body:'두 색이 자연스럽게 이어지는 색을 칠합니다.<br>개체나 페이지를 고른 뒤 누르세요.'")
R("body:'네모·원·화살표·글상자를 넣습니다. <b>끌어서</b> 옮기고 <b>모서리</b>로 크기, <b>위쪽 동그란 손잡이</b>로 돌립니다.'",
  "body:'네모·원·화살표·글상자를 넣습니다.<br><b>끌기</b> = 옮기기 · <b>모서리</b> = 크기 · <b>위 동그란 손잡이</b> = 돌리기'")
R("body:'잠그면 실수로 끌어도 <b>움직이지 않습니다.</b> 누르면 작은 창에서 <b>모두 풀기 · 모두 잠그기</b>. 숫자 = 잠긴 개수. 안 움직이면 <b>왜 막혔는지</b> 알림으로 알려 줍니다.'",
  "body:'잠그면 실수로 끌어도 <b>움직이지 않습니다.</b><br>누르면 <b>모두 풀기 · 모두 잠그기</b> · 숫자 = 잠긴 개수<br>막히면 <b>까닭</b>과 <b>풀기 단추</b>가 알림으로 뜹니다.'")
R("body:'장이 넘어가는 효과는 <b>페이지 설정 › 전환</b>에서 고릅니다. 다른 장으로 건너뛰기는 위쪽 <b>연결</b>.'",
  "body:'장이 넘어가는 효과는 <b>페이지 설정 › 전환</b>에서 고릅니다.<br>다른 장으로 건너뛰기는 위쪽 <b>연결</b>.'")
R("body:'잘못 고쳤으면 <b>실행 취소</b>(Ctrl+Z), 되살리려면 <b>다시 실행</b>(Ctrl+Y). 복사·저장 같은 결과는 화면 아래 <b>알림</b>으로 잠깐 보입니다.'",
  "body:'잘못 고쳤으면 <b>실행 취소</b>(Ctrl+Z), 되살리려면 <b>다시 실행</b>(Ctrl+Y).<br>복사·저장 같은 결과는 화면 아래 <b>알림</b>으로 잠깐 보입니다.'")
R("body:'<b>저장 ▾</b>에 모여 있습니다. 이어서 고칠 땐 <b>HTML 저장</b>(Ctrl+S), 나눠 줄 땐 <b>인쇄 · PDF</b>.'",
  "body:'<b>저장 ▾</b>에 모여 있습니다.<br>이어서 고칠 땐 <b>HTML 저장</b>(Ctrl+S) · 나눠 줄 땐 <b>인쇄 · PDF</b>'")
R("body:'<b>▶ 발표</b>를 누르면 전체 화면으로 시작합니다. 위 도구줄의 <b>발표자 보기</b>를 누르면 새 창에 메모·다음 장·시간이 나옵니다.'",
  "body:'<b>▶ 발표</b>를 누르면 전체 화면으로 시작합니다.<br><b>발표자 보기</b> = 새 창에 메모·다음 장·시간'")

# ── 20) 팝업 오른쪽 위 ✕ 통일: 항목 배치 정리·도형 선택·기호·글씨색·배치 잠금 작은 창(양식·연결·연결도·그라데이션은 이미 있음) ──
R("add('취소 · 현재 배치 유지',()=>renderInspector());dialog.append(actions);",
  "add('취소 · 현재 배치 유지',()=>renderInspector());actions.lastElementChild?.classList.add('pc-adaptive-cancel');dialog.append(actions);")
R(".rv-adaptive-actions button{height:40px;}",
  ".rv-adaptive-actions button{height:40px;}\n.rv-adaptive-actions button.pc-adaptive-cancel{margin-left:auto;background:#fff;border:1px solid #94A3B8;color:#334155;font-weight:700}")
R(".pc-tc-head{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:6px}", ".pc-tc-head{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:6px;padding-right:32px}")
R(".rv-adaptive-dialog h2{margin:0 0 12px;font-size:19px;}", ".rv-adaptive-dialog h2{margin:0 0 12px;padding-right:36px;font-size:19px;}")
X_JS = r"""/* 팝업 오른쪽 위 ✕ 통일(pc-v12510): 없는 창에만 붙임, 닫기는 각 창의 원래 닫기 */
const PC_X={
 '#adaptiveDialog':el=>el.querySelector('.pc-adaptive-cancel')?.click(),
 '#placementPicker':el=>el.querySelector('[data-action=cancelPlacement]')?.click(),
 '#insertPicker':el=>el.querySelector('[data-action=cancelPlacement]')?.click(),
 '#symbolPicker':el=>{el.hidden=true;},
 '#pcTcPanel':()=>{if(typeof pcTcClose==='function')pcTcClose(false);},
 '#pcLockPop':()=>{if(typeof pcLockClose==='function')pcLockClose();}};
function pcAddX(){for(const sel in PC_X){const el=document.querySelector(sel);if(!el||el.querySelector(':scope>.pc-x'))continue;
 if(getComputedStyle(el).position==='static')el.style.position='relative';
 const b=document.createElement('button');b.type='button';b.className='pc-x';b.setAttribute('aria-label','닫기');b.title='닫기 (Esc)';b.textContent='✕';
 b.addEventListener('pointerdown',e=>e.stopPropagation());b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();PC_X[sel](el);});el.append(b);}}
new MutationObserver(()=>pcAddX()).observe(document.body,{childList:true,subtree:true});pcAddX();
"""
R("// Fonts may finish loading after the first layout pass.", X_JS + "// Fonts may finish loading after the first layout pass.")

# ── 21) 항목 [＋ 추가] 단추: 항목 몸통뿐 아니라 그 안쪽 글자·옆 장식(화살표·번호)·바깥 라벨을 골라도 뜸 ──
R(" if(o.role==='cycle-step'&&p.cycle)return {key:'cycle',role:'cycle-step',noun:'항목',count:Number(p.cycle.count||0),max:8};\n return null;}",
  " if(o.role==='cycle-step'&&p.cycle)return {key:'cycle',role:'cycle-step',noun:'항목',count:Number(p.cycle.count||0),max:8};\n return pcStepOwner(p,o);}\n"
  "function pcStepOwner(p,o){ /*pc-v12510 항목 안쪽 글자·옆 장식·라벨 → 그 항목*/\n"
  " const role=p.toc?'toc-entry':p.timeline?'timeline-step':p.cycle?'cycle-step':null;if(!role||o.role===role||o._pcOwn)return null;\n"
  " const items=p.objects.filter(x=>x.role===role&&!x.hidden);let it=o.parentId?items.find(x=>x.id===o.parentId):null;\n"
  " if(!it){const cx=o.x+o.w/2,cy=o.y+o.h/2,m=o.role==='template-decor'?70:0;\n"
  "  it=items.find(x=>cx>=x.x&&cx<=x.x+x.w&&cy>=x.y&&cy<=x.y+x.h)||(m?items.filter(x=>cx>=x.x-m&&cx<=x.x+x.w+m&&cy>=x.y-m&&cy<=x.y+x.h+m).sort((a,b)=>Math.hypot(a.x+a.w/2-cx,a.y+a.h/2-cy)-Math.hypot(b.x+b.w/2-cx,b.y+b.h/2-cy))[0]:null);}\n"
  " return it?pcStepKind(p,{...it,_pcOwn:1}):null;}")

# ── 22) 설정 칸 길잡이: 탭을 가리던 떠다니는 말풍선 → 탭 바로 아래 안내 한 줄 + [열기] 단추(칸이 열리거나 다른 걸 고르면 사라짐) ──
R("function pcCueBubble(el,text){document.querySelector('.pc-cue-bubble')?.remove();if(!el||st.drag||st.editing)return;",
  "function pcCueBubble(el,text){ /*pc-v12510 탭 아래 한 줄 안내*/\n"
  " document.querySelector('.pc-cue-bubble')?.remove();const old=document.getElementById('pcCueBar');if(!el||st.drag||st.editing){old?.remove();return;}\n"
  " const tabs=document.getElementById('inspectorTabs');if(!tabs){return;}const bar=old||document.createElement('div');bar.id='pcCueBar';bar.className='pc-cue-bar';bar.setAttribute('role','status');\n"
  " const isTab=!!el.closest('#inspectorTabs'),what=text.split(' · ')[0],tabName=isTab?(el.childNodes[0]?.textContent||'').trim():'';\n"
  " bar.innerHTML='';const t=document.createElement('span');t.innerHTML=isTab?'<b></b> 설정은 <b class=\"pc-cue-tab\"></b> 탭에':'<b></b> 칸이 접혀 있어요';t.querySelector('b').textContent=what;if(isTab)t.querySelector('.pc-cue-tab').textContent=tabName;\n"
  " const go=document.createElement('button');go.type='button';go.textContent=isTab?'열기 →':'펼치기 ▾';go.addEventListener('click',()=>{const k=pcCueTarget();if(!k)return;\n"
  "  if(isTab)document.querySelector(`#inspectorTabs [data-inspector-tab=\"${k.tab}\"]`)?.click();\n"
  "  setTimeout(()=>{const d=document.querySelector(`#inspector details[data-accordion=\"${k.acc}\"]`);if(d){if(!d.open)d.querySelector('summary')?.click();d.scrollIntoView({block:'nearest'});}},60);});\n"
  " bar.append(t,go);if(!old)tabs.after(bar);return;\n"
  " if(!el||st.drag||st.editing)return;")
R("function pcCue(){document.querySelectorAll('.pc-cue').forEach(e=>e.classList.remove('pc-cue'));\n const t=pcCueTarget();if(!t){pcCueLast='';document.querySelector('.pc-cue-bubble')?.remove();return;}",
  "function pcCue(){document.querySelectorAll('.pc-cue').forEach(e=>e.classList.remove('pc-cue'));\n const t=pcCueTarget();if(!t){pcCueLast='';document.querySelector('.pc-cue-bubble')?.remove();document.getElementById('pcCueBar')?.remove();return;}")
R(" if(!el){pcCueLast='';document.querySelector('.pc-cue-bubble')?.remove();return;}\n el.classList.add('pc-cue');",
  " if(!el){pcCueLast='';document.querySelector('.pc-cue-bubble')?.remove();document.getElementById('pcCueBar')?.remove();return;}\n el.classList.add('pc-cue');")
R(" if(key!==pcCueLast){pcCueLast=key;requestAnimationFrame(()=>pcCueBubble(el,label));}}",
  " if(key!==pcCueLast||!document.getElementById('pcCueBar')){pcCueLast=key;requestAnimationFrame(()=>pcCueBubble(el,label));}}")

# ── 24) 업무 흐름도 글씨색: 칸마다 + 전체. 기본값(자동 대비색)이면 저장 안 함 ──
R("fontSize:clamp(num(f.fontSize,20),12,40),colors:{process:'',decision:'',terminal:''},nodes:[],edges:[]};",
  "fontSize:clamp(num(f.fontSize,20),12,40),colors:{process:'',decision:'',terminal:''},nodes:[],edges:[],...(isHex(f.textColor)?{textColor:f.textColor}:{})};")
R("   mainBranch:n.mainBranch==='no'?'no':'yes',side:n.side==='left'?'left':'right',fill:isHex(n.fill)?n.fill:''});",
  "   mainBranch:n.mainBranch==='no'?'no':'yes',side:n.side==='left'?'left':'right',fill:isHex(n.fill)?n.fill:'',...(isHex(n.color)?{color:n.color}:{})});")
R("const bg=resolve(fillFor(nd));label.style.color=M.isHex(bg)?contrastColor(bg):(nd.type==='process'?colors.ink:colors.onaccent);",
  "const bg=resolve(fillFor(nd));const own=nd.color||f.nodes?.find(x=>x.id===nd.id)?.color;label.style.color=M.isHex(own)?own:M.isHex(f.textColor)?f.textColor:M.isHex(bg)?contrastColor(bg):(nd.type==='process'?colors.ink:colors.onaccent);/*pc-v12510 글씨색*/")
R("<label class=\"prop-row\"><span>도형 색</span><input type=\"color\" data-flow-field=\"fill\" value=\"${E(n.fill||'#FFFFFF')}\"></label><div class=\"inspect-actions\"><button type=\"button\" class=\"inspect-button\" data-flow-action=\"flowFillReset\">테마 기본색</button>",
  "<label class=\"prop-row\"><span>도형 색</span><input type=\"color\" data-flow-field=\"fill\" value=\"${E(n.fill||'#FFFFFF')}\"></label><label class=\"prop-row\"><span>글씨색</span><input type=\"color\" data-flow-field=\"color\" value=\"${E(n.color||f.textColor||'#1E293B')}\"></label><div class=\"inspect-actions\"><button type=\"button\" class=\"inspect-button\" data-flow-action=\"flowFillReset\">테마 기본색</button><button type=\"button\" class=\"inspect-button\" data-flow-action=\"flowColorReset\" ${n.color?'':'disabled'}>글씨색 자동</button>")
R("`<label class=\"prop-row\"><span>연결선 색</span><input type=\"color\" data-flow-global=\"lineColor\" value=\"${E(f.lineColor||'#4B5B6B')}\"></label>`+",
  "`<label class=\"prop-row\"><span>연결선 색</span><input type=\"color\" data-flow-global=\"lineColor\" value=\"${E(f.lineColor||'#4B5B6B')}\"></label>`+`<label class=\"prop-row\"><span>글씨색 (전체)</span><input type=\"color\" data-flow-global=\"textColor\" value=\"${E(f.textColor||'#1E293B')}\"></label>`+(f.textColor||f.nodes.some(x=>x.color)?`<div class=\"inspect-actions\"><button type=\"button\" class=\"inspect-button\" data-flow-action=\"flowTextAuto\">글씨색 모두 자동(바탕 대비)</button></div>`:'')+")
R("else if(field==='lineColor')f.lineColor=value;", "else if(field==='lineColor')f.lineColor=value;else if(field==='textColor'){if(f.textColor===value)return false;f.textColor=value;}")
R("  if(field==='fill'){x.fill=value;return true;}return false;});", "  if(field==='fill'){x.fill=value;return true;}if(field==='color'){if(x.color===value)return false;x.color=value;return true;}return false;});")
R(" if(a==='flowFillReset')",
  " if(a==='flowColorReset'){const n=flowSelectedNode();if(n)flowEdit(f=>{const x=f.nodes.find(k=>k.id===n.id);if(!x||!x.color)return false;delete x.color;return true;});return;}\n if(a==='flowTextAuto'){flowEdit(f=>{let c=!!f.textColor;delete f.textColor;for(const x of f.nodes)if(x.color){delete x.color;c=true;}return c;});return;}\n if(a==='flowFillReset')")

# ── 26) 선명한 색 바탕(크래프톤 빨강 등) 자동 글씨색: 흰색 대비 3 이상이면 흰색 우선(검정이 수치상 근소하게 높아도 눈엔 안 띔) ──
R(" const d=score(dark),l=score(light),color=d>=l?dark:light;\n return {color,worst:Math.max(d,l),middle:samples[4],sampleCount:samples.length};",
  " const d=score(dark),l=score(light),vivid=l>=3&&samples.every(pcVividBg);/*pc-v12510*/const color=vivid?light:d>=l?dark:light;\n return {color,worst:vivid?Math.max(l,4.5):Math.max(d,l),middle:samples[4],sampleCount:samples.length,vivid};")
R("function autoTextContrast(o,page,palettes){",
  "function pcVividBg(hex){ /*pc-v12510 채도 높고 중간 밝기(빨강·파랑·보라 등) = 흰 글씨가 더 잘 보임*/\n if(!M.isHex(hex))return false;const v=String(hex).replace('#','');const f=v.length===3?v.split('').map(c=>c+c).join(''):v.slice(0,6);const [r,g,b]=[0,2,4].map(i=>parseInt(f.slice(i,i+2),16)/255);\n const mx=Math.max(r,g,b),mn=Math.min(r,g,b),L=(mx+mn)/2,S=mx===mn?0:(mx-mn)/(1-Math.abs(2*L-1));return S>=.55&&L>=.28&&L<=.62;}\nfunction autoTextContrast(o,page,palettes){")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.50.0 · 배율 화면·겹침 이름·CSS 우선순위 정리';", "const BUILD_VERSION='PageCraft v12.51.0 · UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤';")
R('Jungmin Jo · PageCraft v12.50.0</span>', 'Jungmin Jo · PageCraft v12.51.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
