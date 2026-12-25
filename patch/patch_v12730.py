"""PageCraft v12.73.0 — 발표 이동 방식 고르기 · 켬·끔은 토글 스위치
기준: v12.72.0 Lite.
 1) 발표 도구줄 [이동: 자동 ▾] → 작은 메뉴 3개. 이 PC에 기억(localStorage pc-nav-mode), 문서 데이터는 그대로
    - 자동(기본): 예전 동작 그대로
    - 순서대로: 연결이 있어도 ←·→·클릭·휠로 1쪽부터 끝까지, 번호+Enter = 그 쪽, ↑·↓ = 이전·다음. 카드 클릭은 그대로
    - 장 이동 포함: 자동 + 장 첫 화면끼리도 ←·→
    연결이 하나도 없는 문서는 늘 순서대로라 단추 꺼짐
 2) 넘길 쪽 정하기를 pcStepId 한 곳으로(발표 화면·앞뒤 단추·발표자 보기 '다음'이 같은 답)
 3) 켬·끔 글자나 바뀌는 글자로 보이던 설정을 토글 스위치(v12.51 #01 모양)로
    발표 [클릭 넘김], 페이지 설정 [양식 장식선 숨기기], 그래프 [범례에 값]·[천 단위 쉼표](옆의 범례 표시·값 레이블과 같은 모양)
    널리 쓰이는 모양은 그대로: 글자 굵게, 소리(스피커), 배치 잠금(자물쇠), 창 안의 체크칸
 4) 앱 안 설명서·단축키 표
Usage: python3 -I patch/patch_v12730.py <PageCraft_v12.72.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
BASE = 'PageCraft v12.72.0 · 편집 도구와 양식 검색 · 그래프 데이터 선택 · 문서 점검'
assert "BUILD_VERSION='" + BASE + "'" in html, 'needs v12.72.0'
assert 'pc-v12730' not in html, 'already patched'

# ── 1) 도구줄 단추·메뉴 ──────────────────────────────────
R("""class="pc-click-next" aria-pressed="true" title="화면 클릭으로 다음 쪽: 켬 · 누르면 끔 (이 PC에 기억)" type="button"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="6.5" y="3" width="11" height="18" rx="5.5"/><path d="M12 6.5v4"/></svg><span class="rv-tb-label-wide">클릭 넘김 켬</span><span class="rv-tb-label-short">클릭 켬</span></button>""",
  """class="pc-click-next" role="switch" aria-checked="true" title="화면 클릭으로 다음 쪽: 켬 · 누르면 끔 (이 PC에 기억)" type="button"><span class="rv-tb-label-wide">클릭 넘김</span><span class="rv-tb-label-short">클릭</span><span class="pc-sw" aria-hidden="true"></span></button><button data-action="pcNavMode" class="pc-nav-mode" aria-haspopup="menu" aria-expanded="false" aria-controls="pcNavPop" title="페이지 이동 방식" type="button"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h15M15 4l4 4-4 4M20 16H5M9 12l-4 4 4 4"/></svg><span class="rv-tb-label-wide">이동: 자동</span><span class="rv-tb-label-short">자동</span><span aria-hidden="true">▾</span></button>""")
def item(mode, name, text):
    return f'<button type="button" class="pc-save-item" role="menuitemradio" aria-checked="false" tabindex="-1" data-nav-mode="{mode}"><b>{name}</b><small>{text}</small></button>'
R("""<div id="presentationViewport"></div></div>""",
  """<div id="presentationViewport"></div><div class="pc-nav-pop" id="pcNavPop" role="menu" aria-label="페이지 이동 방식" hidden>"""
  + item('auto', '자동', '←·→ 같은 장 안에서 이동<br>숫자키 = 그 번호 카드')
  + item('line', '순서대로', '←·→ 1쪽부터 끝까지 이동<br>번호 + Enter = 그 쪽')
  + item('chapter', '장 이동 포함', '자동과 같음<br>장 첫 화면끼리도 ←·→ 이동')
  + """</div></div>""")
R("""#presentation .presentation-top .pc-click-next[aria-pressed="false"]{outline:1px dashed #94a3b8;outline-offset:-4px}
#presentation .presentation-top .pc-click-next[aria-pressed="false"]>*{color:#64748b}""",
  """#presentation .pc-nav-mode .rv-tb-label-wide{display:inline-block;min-width:76px;text-align:center}
.pc-nav-pop{position:fixed;z-index:24000;width:236px;box-sizing:border-box;padding:6px;background:#fff;border:1px solid #D5DEEA;border-radius:12px;box-shadow:0 14px 36px rgba(15,23,42,.18);display:flex;flex-direction:column;gap:2px;font-family:'Noto Sans KR','Malgun Gothic',sans-serif;line-height:1.45;word-break:keep-all;transition:opacity .12s ease-out,transform .12s ease-out}
.pc-nav-pop[hidden]{display:none}
@starting-style{.pc-nav-pop:not([hidden]){opacity:.35;transform:translateY(-4px)}}
.pc-nav-pop [aria-checked="true"] b{color:#1D4ED8}
.pc-nav-pop [aria-checked="true"] b::after{content:'✓';margin-left:6px}
@media(prefers-reduced-motion:reduce){.pc-nav-pop{transition:none}}""")

# 단추가 하나 늘어난 만큼: 짧은 글자로 바뀌는 폭 770 → 1010, 800 이하는 글자 있는 단추의 그림을 뺌(전에도 넘치던 771~860 폭 해결)
R(""" #presentation .rv-tb-label-wide{display:none!important}
 #presentation .rv-tb-label-short{display:inline!important}
}""", """}
@media(max-width:800px){
 #presentation .presentation-actions :is(.pc-pv-btn>svg,.pc-nav-mode>[aria-hidden],.presentation-edit-btn>[aria-hidden],[data-action="printDeck"]>[aria-hidden]){display:none}
}
@media(max-width:1010px){
 #presentation .rv-tb-label-wide{display:none!important}
 #presentation .rv-tb-label-short{display:inline!important}
}
@media(max-width:1140px){
 #presentation:has(#rvPresentationMediaControls:not([hidden])) .rv-tb-label-wide{display:none}
 #presentation:has(#rvPresentationMediaControls:not([hidden])) .rv-tb-label-short{display:inline}
}""")

# ── 2) 이동 규칙 한 곳 ───────────────────────────────────
R("""function navigateSibling(delta){
 const tree=navigationTree();if(!tree.hasEdges)return stepLinear(delta);
 if((tree.depth.get(st.presentId)||0)<2)return false; // Never leave the active chapter.
 const parent=tree.parent.get(st.presentId),siblings=tree.children.get(parent)||[],idx=siblings.indexOf(st.presentId),next=siblings[idx+delta];
 if(next)return slideTo(next,true,{type:delta>0?'slide-left':'slide-right'});
 return false;
}""", """/*pc-v12730 이동 방식(이 PC): auto 자동 · line 순서대로 · chapter 장 이동 포함*/
const PC_NAV_NAME=Object.freeze({auto:['자동','자동'],line:['순서대로','순서'],chapter:['장 포함','장']});
function pcNavMode(){let v=null;try{v=localStorage.getItem('pc-nav-mode');}catch(e){v=st.pcNavMode;}return v==='line'||v==='chapter'?v:'auto';}
function pcNavLine(tree=navigationTree()){return !tree.hasEdges||pcNavMode()==='line';}
function pcNavCardOnly(tree,id){return (tree.depth.get(id)||0)<(pcNavMode()==='chapter'?1:2);} // 카드로만 넘어가는 쪽(목차 · 자동이면 장 첫 화면도)
function pcStepId(delta,id=st.presentId){
 const P=st.project.pages,tree=navigationTree();
 if(pcNavLine(tree))return P[P.findIndex(p=>p.id===id)+delta]?.id||null;
 if(pcNavCardOnly(tree,id))return null;
 const sib=tree.children.get(tree.parent.get(id))||[];return sib[sib.indexOf(id)+delta]||null;
}
function navigateSibling(delta){
 const next=pcStepId(delta);if(!next)return false;
 return pcNavLine()?slideTo(next):slideTo(next,true,{type:delta>0?'slide-left':'slide-right'});
}
function pcNavSync(tree=navigationTree()){
 const b=$('#presentation [data-action=pcNavMode]');if(!b)return;pcNavPop(false);
 const m=pcNavMode(),on=tree.hasEdges||st.project.pages.some(p=>navigationGroups(p).length);
 b.disabled=!on;b.title=on?'페이지 이동 방식 · 누르면 고르기 (이 PC에 기억)':'연결이 없는 문서는 쪽 순서대로 이동합니다';
 b.querySelector('.rv-tb-label-wide').textContent='이동: '+PC_NAV_NAME[m][0];b.querySelector('.rv-tb-label-short').textContent=PC_NAV_NAME[m][1];
 for(const x of $$('#pcNavPop [data-nav-mode]'))x.setAttribute('aria-checked',String(x.dataset.navMode===m));
}
function pcNavPop(open){
 const pop=$('#pcNavPop'),b=$('#presentation [data-action=pcNavMode]');if(!pop||!b||open===!pop.hidden)return;
 pop.hidden=!open;b.setAttribute('aria-expanded',String(open));if(!open)return;
 const r=b.getBoundingClientRect();pop.style.left=Math.max(6,Math.min(r.left,innerWidth-pop.offsetWidth-6))+'px';pop.style.top=r.bottom+8+'px';
 pop.querySelector('[aria-checked=true]')?.focus();
}
function pcNavPick(mode){
 st.pcNavMode=mode;try{mode==='auto'?localStorage.removeItem('pc-nav-mode'):localStorage.setItem('pc-nav-mode',mode);}catch(e){}
 pcGotoClear();const p=st.project.pages.find(x=>x.id===st.presentId);if(p)syncPresentationStepButtons(p);pcPresenterSync();
 pcGotoMsg(document,{auto:'이동 방식: 자동 · ←·→는 같은 장 안에서',line:'이동 방식: 순서대로 · ←·→로 1쪽부터 끝까지',chapter:'이동 방식: 장 이동 포함 · 장 첫 화면끼리도 ←·→'}[mode],1800);
}
document.addEventListener('click',e=>{
 const b=e.target.closest?.('#presentation [data-action=pcNavMode]'),x=b?null:e.target.closest?.('#pcNavPop [data-nav-mode]');if(!b&&!x)return;
 e.preventDefault();e.stopImmediatePropagation();
 if(b){pcNavPop($('#pcNavPop').hidden);return;}
 pcNavPop(false);pcNavPick(x.dataset.navMode);if(!e.detail)$('#presentation [data-action=pcNavMode]').focus(); // 키보드로 골랐을 때만 단추로 돌아감(마우스면 Space가 바로 다음 쪽)
},true);
window.addEventListener('pointerdown',e=>{ // 바깥을 누르면 메뉴만 닫음(그 클릭으로 쪽이 넘어가지 않게)
 const out=!$('#pcNavPop').hidden&&!e.target.closest?.('#pcNavPop,[data-action=pcNavMode]');st.pcNavShut=out;if(out)pcNavPop(false);
},true);
window.addEventListener('keydown',e=>{
 if($('#pcNavPop').hidden)return;const L=$$('#pcNavPop [data-nav-mode]'),i=L.indexOf(document.activeElement),k=e.key;
 if(k==='ArrowDown')L[(i+1)%L.length].focus();else if(k==='ArrowUp')L[(i-1+L.length)%L.length].focus();
 else if(k==='Home')L[0].focus();else if(k==='End')L[L.length-1].focus();
 else if(k==='Escape'){pcNavPop(false);$('#presentation [data-action=pcNavMode]').focus();}
 else{if(!['Enter',' ','Shift','Control','Alt','Meta'].includes(k))pcNavPop(false);return;}
 e.preventDefault();e.stopImmediatePropagation();
},true);
window.addEventListener('resize',()=>pcNavPop(false));""")
R(""" let canPrev,canNext,hint='';
 if(!tree.hasEdges){const i=st.project.pages.findIndex(x=>x.id===p.id);canPrev=i>0;canNext=i<st.project.pages.length-1;}
 else if((tree.depth.get(p.id)||0)<2){canPrev=canNext=false;hint='목차·메인 화면에서는 카드를 눌러 이동합니다 (숫자키 1~9)';}
 else{const sib=tree.children.get(tree.parent.get(p.id))||[],i=sib.indexOf(p.id);canPrev=i>0;canNext=i>=0&&i<sib.length-1;if(!canNext)hint='이 장의 마지막 페이지입니다';}""",
  """ const canPrev=!!pcStepId(-1,p.id),canNext=!!pcStepId(1,p.id);let hint='';
 if(!pcNavLine(tree)){if(pcNavCardOnly(tree,p.id))hint='목차·메인 화면에서는 카드를 눌러 이동합니다 (숫자키 1~9)';else if(!canNext)hint=tree.depth.get(p.id)===1?'마지막 장입니다':'이 장의 마지막 페이지입니다';}
 pcNavSync(tree);""")
R("""function pcPresentNextId(){const id=st.presentId,P=st.project.pages,tree=navigationTree();if(!tree.hasEdges){const i=P.findIndex(p=>p.id===id);return P[i+1]?.id||null;}
 if((tree.depth.get(id)||0)<2)return null;const sib=tree.children.get(tree.parent.get(id))||[];return sib[sib.indexOf(id)+1]||null;}""",
  """function pcPresentNextId(){return pcStepId(1);}""")
# 순서대로일 때는 숫자키가 카드가 아니라 쪽 번호 → 발표자 보기 숫자 배지·고르기 목록도 뺌
R(" try{navigationNumberLabels(s,p);decorateCourtMainIcons(s,p);}catch(e){}\n host.replaceChildren(s);",
  " try{navigationNumberLabels(s,p,pcNavMode()==='line'?'present':'');decorateCourtMainIcons(s,p);}catch(e){}\n host.replaceChildren(s);")
R("else{const g=navigationGroups(p).slice(0,NAV.MAX),box=d.createElement('div');", "else{const g=pcNavMode()==='line'?[]:navigationGroups(p).slice(0,NAV.MAX),box=d.createElement('div');")
R("function pcPresentHasCards(){const p=", "function pcPresentHasCards(){if(pcNavMode()==='line')return false;const p=")
R("doc=e.target?.ownerDocument||document,edges=navigationTree().hasEdges,btn=", "doc=e.target?.ownerDocument||document,edges=!pcNavLine(),btn=")
R(" if(!pcClickOn())return;\n if(e.button!==0", " if(!pcClickOn()||st.pcNavShut)return;\n if(e.button!==0")
# 편집 화면 숫자 배지 풍선말: 순서대로일 때는 숫자키가 카드로 안 감
R("badge.dataset.tip='발표 중 숫자키 '+entry.number+' → '+", "badge.dataset.tip=(pcNavMode()==='line'?'발표 중 카드 클릭 → ':'발표 중 숫자키 '+entry.number+' → ')+")

# ── 3) 켬·끔 = 토글 스위치 ───────────────────────────────
# 체크칸: #01 규칙에 .pc-switch를 함께 묶음 · 단추: 안에 .pc-sw(같은 모양), 상태는 aria-checked
OLD = '#inspector .rv-view-outline-toggle input[type=checkbox]'
for tail in ('{appearance:none', '::before{content', ':checked{background', ':checked::before{transform', ':focus-visible{outline'):
    R(OLD + tail, OLD + tail.split('{')[0] + ',input.pc-switch[type=checkbox]' + tail)
R('.prop-row>input[type=checkbox]:disabled{opacity:.45;cursor:default}', """:is(.prop-row>input,input.pc-switch)[type=checkbox]:disabled{opacity:.45;cursor:default}
.pc-sw{position:relative;flex:none;display:inline-block;width:30px;height:18px;border-radius:999px;background:#94A3B8;transition:background .18s}
.pc-sw::before{content:'';position:absolute;top:2px;left:2px;width:14px;height:14px;border-radius:50%;background:#fff;box-shadow:0 1px 2px rgba(15,23,42,.3);transition:transform .18s}
[aria-checked="true"]>.pc-sw{background:#2563EB}
[aria-checked="true"]>.pc-sw::before{transform:translateX(12px)}""")
R('#inspector .rv-view-outline-toggle input[type=checkbox]::before{transition:none}}', '#inspector .rv-view-outline-toggle input[type=checkbox]::before,input.pc-switch[type=checkbox],input.pc-switch[type=checkbox]::before,.pc-sw,.pc-sw::before{transition:none}}')
R('<input type="checkbox" data-chart-opt="legendValues"', '<input class="pc-switch" type="checkbox" data-chart-opt="legendValues"')
R('<input type="checkbox" data-chart-opt="thousands"', '<input class="pc-switch" type="checkbox" data-chart-opt="thousands"')
# 발표 [클릭 넘김]
R("b.setAttribute('aria-pressed',String(on));b.title='화면 클릭으로 다음 쪽: '", "b.setAttribute('aria-checked',String(on));b.title='화면 클릭으로 다음 쪽: '")
R("""+' (이 PC에 기억)';
 b.querySelector('.rv-tb-label-wide').textContent='클릭 넘김 '+(on?'켬':'끔');b.querySelector('.rv-tb-label-short').textContent='클릭 '+(on?'켬':'끔');}}""", """+' (이 PC에 기억)';}}""")
# 페이지 설정 › 양식 장식선 숨기기
R("""data-action="pageToggleDecor" aria-pressed="${p.hideDecor?'true':'false'}">${p.hideDecor?'양식 장식선 다시 보이기':'양식 장식선 숨기기 (이 페이지)'}</button>""", """data-action="pageToggleDecor" role="switch" aria-checked="${!!p.hideDecor}"><span>양식 장식선 숨기기 (이 페이지)</span><span class="pc-sw" aria-hidden="true"></span></button>""")
R('.inspect-button[data-action=pageToggleDecor][aria-pressed=true]{background:#EEF4FC;border-color:#1D4ED8;color:#1D4ED8}', '.inspect-button[data-action=pageToggleDecor]{display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;margin:8px 0;text-align:left}')

# ── 4) 설명서·단축키 표 ──────────────────────────────────
R("장식선이 거슬리면 페이지 설정의 <b>'장식선 숨기기 (이 페이지)'</b>로 페이지마다", "장식선이 거슬리면 페이지 설정의 <b>[양식 장식선 숨기기]</b> 스위치로 페이지마다")
R("kw:'발표 전체 화면 넘기기 클릭 넘김 발표자 보기", "kw:'발표 전체 화면 넘기기 이동 방식 순서대로 장 이동 클릭 넘김 발표자 보기")
R("""   <li>발표 도구줄 <b>[클릭 넘김 켬/끔]</b>으로""", """   <li>목차형 문서는 발표 도구줄 <b>[이동: 자동 ▾]</b>에서 이동 방식을 고릅니다(이 PC에 기억).<br><b>자동</b>: <kbd>←</kbd>·<kbd>→</kbd>는 같은 장 안에서만 이동하고, 숫자키는 카드로 이동합니다.<br><b>순서대로</b>: <kbd>←</kbd>·<kbd>→</kbd>로 1쪽부터 끝까지, 번호 + <kbd>Enter</kbd>로 원하는 쪽에 갑니다. 카드 클릭도 됩니다.<br><b>장 이동 포함</b>: 자동과 같고, 장 첫 화면끼리도 <kbd>←</kbd>·<kbd>→</kbd>로 이동합니다.</li>
   <li>발표 도구줄 <b>[클릭 넘김]</b> 스위치로""")
R("does:'다음 / 이전 (목차 연결 문서는 같은 장 안에서) · 클릭 넘김은 발표 도구줄 [클릭 넘김]으로 켜기·끄기'", "does:'다음 / 이전 (목차 연결 문서는 같은 장 안에서 · 발표 도구줄 [이동]에서 방식 고르기) · 클릭 넘김은 발표 도구줄 [클릭 넘김]으로 켜기·끄기'")
R("does:'목차 연결 문서: 위 단계 / 첫 카드 · 그 밖: 이전 / 다음'", "does:'목차 연결 문서: 위 단계 / 첫 카드 · 그 밖과 [이동: 순서대로]: 이전 / 다음'")
R("does:'카드 있는 쪽: 그 번호 카드로 / 카드 없는 쪽: 번호를 치고 Enter → 그 쪽으로'", "does:'카드 있는 쪽: 그 번호 카드로 / 카드 없는 쪽과 [이동: 순서대로]: 번호를 치고 Enter → 그 쪽으로'")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='" + BASE + "';", "const BUILD_VERSION='PageCraft v12.73.0 · 발표 이동 방식 고르기 · 켬·끔 토글 스위치';")
R('Jungmin Jo · PageCraft v12.72.0</span>', 'Jungmin Jo · PageCraft v12.73.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
