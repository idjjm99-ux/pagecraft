"""PageCraft v12.68.0 — Shift 크기 조절·화살표 끌어 그리기·흐름도 간편 색·간편바 효과·붙여넣기 방법
기준: v12.67.0 Lite.
 1) Shift+손잡이 끌기 = 크기 조절(전엔 '여러 개 고르기'로 처리돼 아무 일도 안 일어남)
    도형·그림 등: 모서리 손잡이 비율 고정 / 수평·수직선: 곧게(굵기 방향 그대로) / 대각선: 45°
 2) 화살표 끌어 그리기: 끈 방향대로(놓은 곳 = 화살촉). Shift = 0·45·90°. 클릭만 하면 예전 기본 크기
 3) 간편바 나타남: 투명도 0.4→1·4px → 0.2→1·8px, 0.16초 빠른 감속. 첫 순간부터 클릭 가능 그대로.
    다른 개체로 옮길 때 내용 흐림 0.45 → 0.25
 4) 간편바 자리: 다 그린 높이로 다시 맞춤(흐름도 54→61 차이). 틈 11px 안 되면 6px까지 좁혀 개체 안 가림.
    흐름도 간편바 단추 높이 49 → 44(다른 간편바와 같게)
 5) 흐름도 색·크기 바로 고치기: 간편바 = 글자 크기·도형 색(흐름도 전체, 글씨색은 바탕 대비 자동),
    단계 편집바 = 이 단계 도형 색·글씨색
 6) 그래프 간편바 '📋 붙여넣기' → '📋 붙여넣기 방법'(설명 창 단추임을 누르기 전에 알게)
 7) 단축키 표: Shift+손잡이 끌기 · 화살표 끌어 그리기
 8) 발표 '클릭 넘김' 켜기·끄기 단추(기본 켬, 이 PC에 기억). 끄면 키·휠·단추로만 넘김
Usage: python3 -I patch/patch_v12680.py <PageCraft_v12.67.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.67.0 · 표 칸 맞춤·표 높이 자동·발표 넘김 키·숫자 배지 숨김'" in html, 'needs v12.67.0'
assert 'pc-v12680' not in html, 'already patched'

# ── 1) Shift+손잡이 끌기 = 크기 조절 ─────────────────────────────
# 원인: startDrag가 Shift를 '더하기 선택'으로 보고, 이미 고른 개체면 선택만 바꾸고 끝냄 → 손잡이를 잡아도 크기 조절 안 됨
R("const additive=e.ctrlKey||e.metaKey||e.shiftKey,wasSelected=st.selected.has(id)&&st.selected.size===1;",
  "const additive=e.ctrlKey||e.metaKey||(e.shiftKey&&!handle)/*pc-v12680 Shift+손잡이 = 크기 조절*/,wasSelected=st.selected.has(id)&&st.selected.size===1;")
R("function applyDrag(d){const p=d.last;if(!p)return;",
  """function pcShiftKeep(d,p,dx,dy){ /*pc-v12680 Shift+손잡이: 도형·그림 비율 고정 · 수평/수직선 곧게 · 대각선 45°*/
 if(!p.shift||!d.corner)return null;
 const tops=d.frames.filter(f=>!d.frames.some(g=>g.id===f.parentId));if(tops.length!==1)return null;
 const f=tops[0],o=obj(f.id);if(!o||Number(o.rotation))return null;
 const c=d.corner,E=c.includes('e'),Wc=c.includes('w'),S=c.includes('s'),N=c.includes('n'),dir=o.kind==='line'?(o.lineDirection||'h'):'';
 if(dir==='h')return {dx,dy:0};if(dir==='v')return {dx:0,dy};
 if(!(E||Wc)||!(S||N))return null; // 변 손잡이: 한 방향만 → 그대로
 let w=f.w+(E?dx:-dx),h=f.h+(S?dy:-dy);
 if(dir){const s=M.clamp((w+h)/2,45,Math.min(M.W,M.H));w=s;h=s;}
 else{const k=M.clamp(Math.max(w/f.w,h/f.h),Math.max(45/f.w,30/f.h),Math.min(M.W/f.w,M.H/f.h));w=f.w*k;h=f.h*k;}
 return {dx:E?w-f.w:f.w-w,dy:S?h-f.h:f.h-h};
}
function applyDrag(d){const p=d.last;if(!p)return;""")
R(" if(!pcG&&st.snapEnabled&&!p.alt&&d.corner&&d.frames.length&&!(d.frames.length===1&&Number(obj(d.frames[0].id)?.rotation))){const rs=pcResizeSnap(d,dx,dy);",
  " const pcK=pcShiftKeep(d,p,dx,dy);if(pcK){dx=pcK.dx;dy=pcK.dy;} /*pc-v12680 Shift 크기 조절: 맞춤 안내선보다 비율·각도 우선*/\n"
  " if(!pcG&&!pcK&&st.snapEnabled&&!p.alt&&d.corner&&d.frames.length&&!(d.frames.length===1&&Number(obj(d.frames[0].id)?.rotation))){const rs=pcResizeSnap(d,dx,dy);")

# ── 2) 화살표 끌어 그리기 ───────────────────────────────────────
R("placeAt({x,y,w,h},{shift:e.shiftKey});",
  "placeAt({x,y,w,h,sx:start.pt.x,sy:start.pt.y,vx:end.x-start.pt.x,vy:end.y-start.pt.y},{shift:e.shiftKey});")
R(" if(kind==='line'){\n  if(pending.lineDirection==='d'){",
  " if(kind==='line'&&pending.lineArrow&&Math.hypot(position.vx||0,position.vy||0)>=20){const q=pcArrowBox(position,opts.shift,pending.lineArrow);x=q.x;y=q.y;w=q.w;h=q.h;pending.lineDirection=q.dir;pending.lineArrow=q.arrow;} /*pc-v12680*/\n"
  " else if(kind==='line'){\n  if(pending.lineDirection==='d'){")
R("function placeAt(position,opts={}){",
  """function pcArrowBox(q,shift,arrow){ /*pc-v12680 화살표 끌어 그리기: 끈 방향대로(놓은 곳 = 화살촉) · Shift 0·45·90°*/
 const P=8,T=32,vx=q.vx,vy=q.vy;let ax=Math.abs(vx),ay=Math.abs(vy);const deg=Math.atan2(ay,ax)*180/Math.PI;
 const dir=deg<(shift?22.5:8)?'h':deg>(shift?67.5:82)?'v':(vx>0)===(vy>0)?'anti':'d';
 const fwd=dir==='h'?vx>=0:dir==='v'?vy>=0:vx>0,head=arrow==='both'?'both':(fwd?'end':'start');
 if(dir==='h')return {x:Math.min(q.sx,q.sx+vx)-P,y:q.sy-T/2,w:ax+2*P,h:T,dir,arrow:head};
 if(dir==='v')return {x:q.sx-T/2,y:Math.min(q.sy,q.sy+vy)-P,w:T,h:ay+2*P,dir,arrow:head};
 if(shift){const s=(ax+ay)/2;ax=s;ay=s;}
 const ex=q.sx+Math.sign(vx)*ax,ey=q.sy+Math.sign(vy)*ay;
 return {x:Math.min(q.sx,ex)-P,y:Math.min(q.sy,ey)-P,w:ax+2*P,h:ay+2*P,dir,arrow:head};
}
function placeAt(position,opts={}){""")
R("$('#placementHint').textContent=`${M.TYPE_LABEL[kind]} 배치: 화면을 클릭하거나 드래그하세요 · Esc 취소`;",
  "$('#placementHint').textContent=kind==='line'&&opts.lineArrow?'화살표 그리기: 시작점에서 끝점까지 끄세요 · Shift 45° 단위 · 클릭만 하면 기본 크기 · Esc 취소':`${M.TYPE_LABEL[kind]} 배치: 화면을 클릭하거나 드래그하세요 · Esc 취소`; /*pc-v12680*/")
R("hint.textContent=value==='line-d'?'Shift → 반대 기울기':'Shift → 수직선';",
  "hint.textContent=value==='line-d'?'Shift → 반대 기울기':value==='line-arrow'?'끄는 방향대로 · Shift 45°':'Shift → 수직선';")

# ── 3) 간편바 나타남 효과 ───────────────────────────────────────
R(".quick-bar{position:fixed;z-index:9500;display:flex;gap:3px;background:white;border:1px solid #d2e1ef;border-radius:11px;padding:5px;box-shadow:0 9px 30px #0f2c4640;transition:opacity .14s ease-out,transform .14s ease-out,display .14s allow-discrete;}",
  ".quick-bar{position:fixed;z-index:9500;display:flex;gap:3px;background:white;border:1px solid #d2e1ef;border-radius:11px;padding:5px;box-shadow:0 9px 30px #0f2c4640;transition:opacity .16s cubic-bezier(.2,.8,.3,1),transform .16s cubic-bezier(.2,.8,.3,1),display .16s allow-discrete;}")
R("@starting-style{.quick-bar:not([hidden]){opacity:.4;transform:translateY(4px)}}",
  "@starting-style{.quick-bar:not([hidden]){opacity:.2;transform:translateY(8px)}}")
R("/*pc-v12660 간편바: 다른 개체로 옮기면 내용이 0.14초 흐림→또렷(바로 클릭 가능)*/",
  "/*pc-v12660 간편바: 다른 개체로 옮기면 내용이 흐림→또렷(바로 클릭 가능) · pc-v12680 0.25→1, 0.16초*/")
R("const a=bar.querySelector('.quick-payload')?.animate([{opacity:.45},{opacity:1}],{duration:140,easing:'ease-out'});",
  "const a=bar.querySelector('.quick-payload')?.animate([{opacity:.25},{opacity:1}],{duration:160,easing:'cubic-bezier(.2,.8,.3,1)'});")

# ── 4) 간편바 자리: 다 그린 높이로 · 틈 좁혀 개체 안 가림 ─────────────
R("const down=bottom+11;if(down<=hi){pcQuickCramp(0);return down;}pcQuickCramp(1);return Math.max(65,up);}",
  "const down=bottom+11;if(down<=hi){pcQuickCramp(0);return down;}if(top-h-6>=lo){pcQuickCramp(0);return lo;}if(bottom+6<=hi){pcQuickCramp(0);return hi;}/*pc-v12680 틈 11px이 안 되면 6px까지 좁혀 개체를 안 가림*/pcQuickCramp(1);return Math.max(65,up);}")
R("if(Math.abs(L-(parseFloat(bar.style.left)||0))>.5)bar.style.left=Math.round(L)+'px';});",
  """if(Math.abs(L-(parseFloat(bar.style.left)||0))>.5)bar.style.left=Math.round(L)+'px';});
EXT.on('afterQuickBar',()=>{ /*pc-v12680 다 그린 높이로 위아래 자리 다시(놓을 때 잰 높이와 다르면: 흐름도 54→61 등). 맨 끝에 등록*/
 const bar=document.getElementById('quickBar');if(!bar||bar.hidden||st.drag||!window.pcQuickFitY)return;
 const T=parseFloat(bar.style.top);if(!Number.isFinite(T))return;const was=bar.dataset.pcCramped,y=Math.round(pcQuickFitY(T,bar.offsetHeight));
 if(bar.dataset.pcCramped){if(!was)delete bar.dataset.pcCramped;return;} // 어디에도 안 들어가면 앞 단계(개체 피하기) 자리 그대로
 if(Math.abs(y-T)>.5){bar.style.top=y+'px';window.pcRotAvoid?.();}});""")
R(".rv-quick-flow-tools{display:inline-flex;gap:2px;margin-right:6px;padding-right:6px;border-right:1px solid #E0E8F0}",
  ".rv-quick-flow-tools{display:inline-flex;align-items:center;gap:2px;margin-right:6px;padding-right:6px;border-right:1px solid #E0E8F0}")
R(".rv-quick-flow-tools button{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;min-width:44px!important;min-height:49px;",
  ".rv-quick-flow-tools button{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;min-width:44px!important;min-height:44px;")

# ── 5) 흐름도 색·크기 바로 고치기 ─────────────────────────────────
R("<small>자동 정렬</small></button>';\n payload.prepend(box);});",
  "<small>자동 정렬</small></button>'+pcFlowQuickHTML(o);\n payload.prepend(box);});")
R("EXT.on('afterMark',()=>{if(st.flowNode&&!(st.selected.size===1&&st.selected.has(st.flowNode.objId)))st.flowNode=null;decorateFlowSelection();});",
  """EXT.on('afterMark',()=>{if(st.flowNode&&!(st.selected.size===1&&st.selected.has(st.flowNode.objId)))st.flowNode=null;decorateFlowSelection();});
/*pc-v12680 흐름도 색·크기: 간편바 = 흐름도 전체(글자 크기·도형 색) · 단계 편집바 = 이 단계(도형 색·글씨색). 색 칸엔 지금 화면에 보이는 색*/
function pcHexOf(c){c=String(c||'').trim();if(/^#[0-9a-f]{6}$/i.test(c))return c;const m=c.match(/\\d+(\\.\\d+)?/g);return m&&m.length>=3?'#'+m.slice(0,3).map(v=>Math.round(+v).toString(16).padStart(2,'0')).join(''):'';}
function pcFlowShown(o,n){const host=$(`#stageHost .rv-object[data-object-id="${CSS.escape(o.id)}"]`);
 const sh=host?.querySelector(`[data-flow-shape="${CSS.escape(n.id)}"]`),el=host?.querySelector(`.rv-flow-node[data-flow-node="${CSS.escape(n.id)}"]`);
 return {fill:pcHexOf(n.fill)||pcHexOf(sh?.getAttribute('fill'))||'#FFFFFF',color:pcHexOf(n.color)||pcHexOf(el?.style.color)||pcHexOf(o.flow?.textColor)||'#1E293B'};}
function pcFlowQuickHTML(o){const f=o.flow||{},N=f.nodes||[],n=N.find(x=>x.type==='process'&&!x.fill)||N.find(x=>!x.fill)||N[0],s=n?pcFlowShown(o,n):{fill:'#FFFFFF',color:'#1E293B'}; // 따로 칠한 단계 말고 흐름도 기본 색
 return '<span class="sep"></span>'+`<label class="quick-size-wrap" title="흐름도 전체 글자 크기 (12~40)">글자 크기 <input data-flow-q="fontSize" type="number" min="12" max="40" step="1" value="${Number(f.fontSize)||20}" aria-label="흐름도 글자 크기"></label>`
  +`<label class="rv-quick-caption-color" title="모든 단계 도형 색(글씨색은 바탕에 맞춰 자동) · 한 단계만: 그 단계를 한 번 더 클릭"><input class="quick-color-input" type="color" data-flow-q="fill" value="${s.fill}" aria-label="모든 단계 도형 색"><small>도형 색</small></label>`;}
function pcFlowNodeColors(o,n){const s=pcFlowShown(o,n);
 return `<label class="pc-flow-color" title="이 단계 도형 색"><input type="color" data-flow-q="nodeFill" value="${s.fill}" aria-label="이 단계 도형 색"><small>도형 색</small></label><label class="pc-flow-color" title="이 단계 글씨색"><input type="color" data-flow-q="nodeColor" value="${s.color}" aria-label="이 단계 글씨색"><small>글씨색</small></label>`;}
function pcFlowQuick(k,v){const o=flowTarget();if(!o)return;
 if(k==='fontSize')return flowGlobal('fontSize',v);
 if(k==='nodeFill')return flowField('fill',v);if(k==='nodeColor')return flowField('color',v);
 if(k==='fill'&&flowEdit(f=>{f.colors={process:v,decision:v,terminal:v};for(const x of f.nodes)x.fill='';return true;}))status('모든 단계 도형 색 변경 · 한 단계만: 그 단계를 한 번 더 클릭 · Ctrl+Z로 되돌리기');}
document.addEventListener('change',e=>{const el=e.target.closest?.('#quickBar [data-flow-q],#rvFlowNodeBar [data-flow-q]');if(!el)return;e.stopImmediatePropagation();pcFlowQuick(el.dataset.flowQ,el.value);},true);""")
R("+btn('flowDelete','✕','삭제','단계 삭제 · 앞뒤 연결 자동 정리');",
  "+btn('flowDelete','✕','삭제','단계 삭제 · 앞뒤 연결 자동 정리')+pcFlowNodeColors(o,n);")
R(".rv-flow-node-bar button:disabled{opacity:.32;cursor:not-allowed}",
  ".rv-flow-node-bar button:disabled{opacity:.32;cursor:not-allowed}\n"
  ".rv-flow-node-bar .pc-flow-color{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-width:44px;padding:4px 6px;border-radius:7px;cursor:pointer}\n"
  ".rv-flow-node-bar .pc-flow-color:first-of-type{border-left:1px solid #E2E8F0;border-radius:0 7px 7px 0}\n"
  ".rv-flow-node-bar .pc-flow-color:hover{background:#EEF4FF}\n"
  ".rv-flow-node-bar .pc-flow-color input{display:block;width:26px;height:16px;margin:0;padding:0;border:2px solid #7e92a4;border-radius:4px;background:#fff;cursor:pointer}\n"
  ".rv-flow-node-bar .pc-flow-color small{font-size:11px;font-weight:600;color:#475569;white-space:nowrap}")

# ── 6) 그래프 간편바 '붙여넣기 방법' ─────────────────────────────
R("b.title='엑셀 표를 그래프에 붙여넣는 방법';b.textContent='📋 붙여넣기';",
  "b.title='엑셀 표를 그래프에 붙여넣는 방법 보기 (설명 창)';b.textContent='📋 붙여넣기 방법';b.setAttribute('aria-haspopup','dialog'); /*pc-v12680*/")

# ── 7) 단축키 표 ───────────────────────────────────────────────
R("{keys:'빈 곳 끌기 (Shift·Ctrl: 더하기 · Esc: 취소)'",
  "{keys:'Shift+손잡이 끌기',when:'개체 선택',does:'크기 조절: 도형·그림 비율 고정 · 수평·수직선 곧게 · 대각선 45°',where:'pcShiftKeep'},\n"
  " {keys:'끌어 그리기 (Shift: 45° 단위)',when:'화살표 놓기',does:'끈 방향대로 화살표(놓은 곳 = 화살촉) · 클릭만 하면 기본 크기',where:'pcArrowBox'},\n"
  " {keys:'빈 곳 끌기 (Shift·Ctrl: 더하기 · Esc: 취소)'")

# ── 8) 발표: 화면 클릭 넘김 켜기·끄기(사용자 요청: 선택 사항으로) ─────────────
# 기본 켬(v12.67 동작 그대로). 끄면 키·휠·단추로만 넘김. 이 PC에 기억(문서 데이터 아님)
R('<span class="rv-tb-label-short">다음</span><span aria-hidden="true">›</span></button>',
  '<span class="rv-tb-label-short">다음</span><span aria-hidden="true">›</span></button>'
  '<button data-action="pcClickNext" class="pc-click-next" aria-pressed="true" title="화면 클릭으로 다음 쪽: 켬 · 누르면 끔 (이 PC에 기억)" type="button">'
  '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="6.5" y="3" width="11" height="18" rx="5.5"/><path d="M12 6.5v4"/></svg>'
  '<span class="rv-tb-label-wide">클릭 넘김 켬</span><span class="rv-tb-label-short">클릭 켬</span></button>')
R('#presentation .rv-toolbar-mute.is-muted{background:#fff4f4!important;border-color:#efbaba!important}',
  '#presentation .rv-toolbar-mute.is-muted{background:#fff4f4!important;border-color:#efbaba!important}\n'
  '#presentation .presentation-top .pc-click-next[aria-pressed="false"]{outline:1px dashed #94a3b8;outline-offset:-4px}\n'
  '#presentation .presentation-top .pc-click-next[aria-pressed="false"]>*{color:#64748b}')  # 끔 표시: !important 없이(배경·테두리·그림자는 앞 규칙이 !important라 점선 안쪽 테두리·회색 글자로)
R("function pcPresentClick(e){ /*빈 곳 클릭 = 다음 (연결 개체·영상·단추·글 고르기는 빼고)*/\n if(e.button!==0",
  """function pcClickOn(){try{return localStorage.getItem('pc-click-next')!=='0';}catch(e){return st.pcClickNext!==false;}} /*pc-v12680 화면 클릭 넘김 켬·끔(이 PC)*/
function pcClickSync(){const on=pcClickOn();for(const b of document.querySelectorAll('#presentation [data-action=pcClickNext]')){b.setAttribute('aria-pressed',String(on));b.title='화면 클릭으로 다음 쪽: '+(on?'켬 · 누르면 끔':'끔 · 누르면 켬')+' (이 PC에 기억)';
 b.querySelector('.rv-tb-label-wide').textContent='클릭 넘김 '+(on?'켬':'끔');b.querySelector('.rv-tb-label-short').textContent='클릭 '+(on?'켬':'끔');}}
document.addEventListener('click',e=>{const b=e.target.closest?.('#presentation [data-action=pcClickNext]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();
 const on=!pcClickOn();st.pcClickNext=on;try{localStorage.setItem('pc-click-next',on?'1':'0');}catch(x){}pcClickSync();pcGotoMsg(document,on?'화면 클릭 = 다음 쪽 (켬)':'화면 클릭 넘김 끔 · →·Space·휠로 넘기기',1800);},true);
pcClickSync();
function pcPresentClick(e){ /*빈 곳 클릭 = 다음 (연결 개체·영상·단추·글 고르기는 빼고)*/
 if(!pcClickOn())return;
 if(e.button!==0""")
R("next.title=canNext?'다음 페이지 (→ · Space · 클릭)'",
  "next.title=canNext?'다음 페이지 (→ · Space'+(pcClickOn()?' · 클릭':'')+')'")
R("does:'다음 / 이전 (목차 연결 문서는 같은 장 안에서)',where:'pcPresentKey'}",
  "does:'다음 / 이전 (목차 연결 문서는 같은 장 안에서) · 클릭 넘김은 발표 도구줄 [클릭 넘김]으로 켜기·끄기',where:'pcPresentKey'}")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.67.0 · 표 칸 맞춤·표 높이 자동·발표 넘김 키·숫자 배지 숨김';", "const BUILD_VERSION='PageCraft v12.68.0 · Shift 크기 조절·화살표 끌어 그리기·흐름도 간편 색·간편바 효과';")
R('Jungmin Jo · PageCraft v12.67.0</span>', 'Jungmin Jo · PageCraft v12.68.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
