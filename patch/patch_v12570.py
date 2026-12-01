"""PageCraft v12.57.0 — 사용법 카드 안 움직이는 그림
기준: v12.56.0 Lite.
 1) 사용법 14단계마다 카드 왼쪽에 작은 움직이는 그림(가짜 화면 + 마우스). 실제 문서·화면은 안 건드림
    - 그림은 되풀이, 단계를 넘기거나 닫으면 멈춤. '동작 줄이기' 설정이면 끝 장면만 멈춘 그림으로
 2) 카드: 그림 | 설명 두 칸(넓이 420 → 600px). 질문·도움말 카드는 그대로
 3) 연습 페이지·자동 시연(v12.57 보류본)은 넣지 않음. v12.56 '▶ 해 보기'는 그대로
Usage: python3 -I patch/patch_v12570.py <PageCraft_v12.56.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.56.0 · 한 기능 한 자리'" in html, 'needs v12.56.0'
assert 'pc-v12570' not in html, 'already patched'

# ── 1) 단계마다 그림 이름(ga) ──
for title, key in [('양식으로 페이지 추가', 'addPage'), ('글씨', 'text'), ('설정 찾기', 'find'), ('도형', 'shape'),
                   ('배경색', 'bg'), ('테마', 'theme'), ('좌우 교환', 'swap'), ('배치 잠금', 'lock'),
                   ('표와 그래프', 'table'), ('영상', 'media'), ('화면 전환 방법', 'trans'),
                   ('실행 취소 · 다시 실행', 'undo'), ('저장 · PDF', 'save'), ('발표하기', 'present')]:
    R(f"title:'{title}',body:", f"ga:'{key}',title:'{title}',body:")

# ── 2) 그림 장면 + 재생기 ──
GA = r"""let PC_GA_RUN=0; /*pc-v12570 사용법 카드 안 움직이는 그림: 가짜 화면 + 마우스. 실제 문서는 안 건드림*/
const gaD=(c,l,t,w,h,x='',s='')=>`<div class="${c}" style="left:${l}px;top:${t}px${w==null?'':';width:'+w+'px'}${h==null?'':';height:'+h+'px'}${s?';'+s:''}">${x}</div>`;
const gaBar=x=>gaD('pga-bar',0,0,200,22,x),gaB=(c,l,x)=>gaD('pga-b '+c,l,3,null,null,x),gaLn=(l,t,w)=>gaD('pga-ln',l,t,w,4);
const gaToast=(l,t,w,x)=>gaD('pga-pop pga-tst',l,t,w,18,x);
// 장면: h = 그림, s = 순서 [m 이동 / c 누름 / d·u 끌기 시작·끝 / + - 표시 켜고 끄기 / s 자리·크기 / t 글자 / k 한 글자씩 / w 쉬기]
const PC_GA={
 addPage:{h:gaBar(gaB('k1',6,'＋ 페이지 추가')+gaB('',84,'양식 변경'))
  +gaD('pga-pl',6,28,30,90,gaD('pga-pg c1',0,0,30,21,gaD('pga-band',0,0,30,6))+gaD('pga-pg c3',0,25,30,21,gaD('pga-band',0,0,30,6))+gaD('pga-pg pga-op c2 pga-new',0,50,30,21,gaD('pga-band',0,0,30,6)))
  +gaD('pga-sl c1',42,28,152,90,gaD('pga-band',0,0,152,22)+gaLn(12,34,90)+gaLn(12,46,120)+gaLn(12,58,70))
  +gaD('pga-pop',42,25,152,62,'<span class="pga-cap">양식 고르기</span>'+gaD('pga-tl c1 t1',8,22,40,30,gaD('pga-band',0,0,40,9))+gaD('pga-tl c2 t2',56,22,40,30,gaD('pga-band',0,0,40,9))+gaD('pga-tl c3 t3',104,22,40,30,gaD('pga-band',0,0,40,9))),
  s:[['m','.k1'],['c'],['+','.pga-pop'],['m','.t2'],['c'],['+','.t2','sel',380],['-','.pga-pop'],['+','.pga-new'],['-','.pga-sl','c1',0],['+','.pga-sl','c2',700]]},
 text:{h:gaD('pga-sl',8,8,184,108,gaD('pga-tx',36,54,112,26,'안녕하세요')
  +gaD('pga-pop pga-qb',8,6,150,22,'<span>14</span><span class="q-b"><b>B</b></span><span class="q-u"><u>U</u></span><span class="q-a">A<em></em></span><span class="q-m">⋯</span>')
  +gaD('pga-pop pga-more',56,30,118,17,'글꼴 · 그라데이션 · 기호')),
  s:[['m','.pga-tx'],['c'],['+','.pga-tx','sel',0],['+','.pga-qb'],['m','.q-b'],['c'],['+','.pga-tx','bold'],['m','.q-a'],['c'],['+','.pga-tx','blue'],['m','.q-m'],['c'],['+','.pga-more','on',800]]},
 find:{h:gaBar(gaD('pga-in',6,3,110,16,'<span class="pga-ph">⌕ 설정 찾기</span><span class="pga-ty"></span>'))
  +gaD('pga-sl',6,66,110,52,gaD('pga-sh',30,10,50,30))
  +gaD('pga-pnl',122,26,72,92,'<span class="pga-cap">상세 설정</span>'+gaD('pga-rw',6,20,60,14,'테두리')+gaD('pga-rg',4,42,64,30,'배경 투명도'+gaD('pga-trk',4,20,54,3,gaD('pga-knob',50,-4,10,10)+gaD('pga-a ka',23,1,0,0))))
  +gaD('pga-pop pga-ls',6,22,110,40,gaD('pga-row r1',4,4,102,15,'배경 투명도')+gaD('pga-row',4,21,102,15,'글자 투명도')),
  s:[['m','.pga-in'],['c'],['+','.pga-in','foc',0],['k','.pga-ty','투명'],['+','.pga-ls'],['m','.r1'],['c'],['-','.pga-ls'],['+','.pga-rg','glow'],['m','.pga-knob'],['d'],['s','.pga-knob','left:18px'],['+','.pga-sl','fade',0],['m','.ka'],['u'],['w',600]]},
 shape:{h:gaBar(gaB('k1',6,'도형')+gaB('',38,'글상자')+gaB('',80,'그림'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-sh pga-op sel',24,30,50,30,'<div class="pga-hd hd1"></div><div class="pga-hd hd2"></div>')+gaD('pga-a a1',109,53,0,0)+gaD('pga-a a2',158,80,0,0)+gaD('pga-a a3',134,31,0,0)),
  s:[['m','.k1'],['c'],['+','.pga-sh'],['m','.pga-sh'],['d'],['s','.pga-sh','left:84px;top:38px'],['m','.a1',700],['u'],['m','.hd1'],['d'],['s','.pga-sh','width:74px;height:42px'],['m','.a2',700],['u'],['m','.hd2'],['d'],['+','.pga-sh','rot',0],['m','.a3',700],['u'],['w',500]]},
 bg:{h:gaBar('<span class="pga-lb" style="left:6px;top:5px">페이지 배경</span>'+gaD('pga-sw',62,4,14,14))
  +gaD('pga-sl',8,30,184,88,gaD('pga-sh',96,20,64,40)+gaLn(14,22,64)+gaLn(14,34,50)+gaLn(14,46,70))
  +gaD('pga-pop pga-pal',46,22,96,22,gaD('pga-dot',6,5,12,12,'','background:#fff')+gaD('pga-dot',24,5,12,12,'','background:#E0F2FE')+gaD('pga-dot d3',42,5,12,12,'','background:#FEF3C7')+gaD('pga-dot',60,5,12,12,'','background:#DCFCE7')+gaD('pga-dot',78,5,12,12,'','background:#FCE7F3')),
  s:[['m','.pga-sw'],['c'],['+','.pga-pal'],['m','.d3'],['c'],['-','.pga-pal'],['+','.pga-sw','y',0],['+','.pga-sl','bgy',900]]},
 theme:{h:gaBar(gaD('pga-sel',6,3,92,16,'<span class="pga-st">테마: 바다</span> ▾'))
  +gaD('pga-sl pga-th',8,28,184,90,gaD('pga-band',0,0,184,20)+gaD('pga-c',16,32,36,36)+gaD('pga-r',66,36,50,28)+gaLn(128,36,44)+gaLn(128,48,34)+gaLn(128,60,40))
  +gaD('pga-pop pga-ls',6,22,92,60,gaD('pga-row',4,4,84,16,'<i style="background:#1D4ED8"></i><i style="background:#38BDF8"></i>바다')+gaD('pga-row',4,22,84,16,'<i style="background:#15803D"></i><i style="background:#A3E635"></i>숲')+gaD('pga-row r3',4,40,84,16,'<i style="background:#C2410C"></i><i style="background:#FBBF24"></i>노을')),
  s:[['m','.pga-sel'],['c'],['+','.pga-ls'],['m','.r3'],['c'],['-','.pga-ls'],['t','.pga-st','테마: 노을',0],['+','.pga-th','th3',1000]]},
 swap:{h:gaD('pga-sl',6,20,116,84,gaD('pga-img',8,12,48,60,gaD('pga-mt',8,30,32,22))+gaD('pga-txb',62,16,46,56,gaLn(0,0,46)+gaLn(0,12,38)+gaLn(0,24,44)+gaLn(0,36,30)))
  +gaD('pga-pnl',128,6,66,112,gaD('pga-tab',4,4,26,14,'개체')+gaD('pga-tab t2',32,4,30,14,'페이지')+gaD('pga-op pga-pn2',4,26,58,20,gaD('pga-b k2',0,0,null,null,'⇄ 좌우 교환'))),
  s:[['m','.t2'],['c'],['+','.t2','hot',0],['+','.pga-pn2'],['m','.k2'],['c'],['s','.pga-img','left:60px'],['s','.pga-txb','left:8px',1000]]},
 lock:{h:gaD('pga-sl',8,8,184,108,gaD('pga-lk',30,22,110,26,'제목 글씨<div class="pga-lock"></div>')+gaD('pga-a a1',118,44,0,0)+gaD('pga-a a2',105,62,0,0)
  +gaToast(22,82,140,'잠긴 개체예요 <span class="pga-tb">풀기</span>')),
  s:[['m','.pga-lk'],['d'],['+','.pga-lk','shk',0],['m','.a1',500],['u'],['-','.pga-lk','shk',0],['+','.pga-tst'],['m','.pga-tb'],['c'],['+','.pga-lock','open'],['-','.pga-tst'],['m','.pga-lk'],['d'],['s','.pga-lk','left:50px;top:49px'],['m','.a2',700],['u'],['w',500]]},
 table:{h:gaBar(gaB('k1',6,'표')+gaB('',28,'그래프'))
  +gaD('pga-sl',8,28,118,90,gaD('pga-op pga-tbl',10,14,66,43))
  +gaD('pga-pop pga-pnl pga-tp',132,28,62,64,'<span class="pga-cap">칸 · 수치</span>'+gaD('pga-rw',4,20,54,16,'줄 3 <b>＋</b>')+gaD('pga-rw',4,40,54,16,'<span class="pga-cn">칸 3</span> <b class="p2">＋</b>')),
  s:[['m','.k1'],['c'],['+','.pga-tbl'],['m','.pga-tbl'],['c'],['+','.pga-tbl','sel',0],['+','.pga-tp'],['m','.p2'],['c'],['s','.pga-tbl','width:88px'],['t','.pga-cn','칸 4',900]]},
 media:{h:gaBar(gaB('k1',6,'미디어')+gaB('k2',112,'▶ 영상 확인'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-op pga-vid',30,10,110,64,gaD('pga-play',43,20,24,24,'▶')+gaD('pga-prog',8,54,94,4,gaD('pga-fill',0,0,94,4)))),
  s:[['m','.k1'],['c'],['+','.pga-vid'],['m','.k2'],['c'],['+','.pga-vid','play',2100]]},
 trans:{h:gaD('pga-stg',6,20,116,84,gaD('pga-sl sa',0,0,116,84,gaD('pga-band',0,0,116,18)+gaLn(10,30,80)+gaLn(10,42,60))+gaD('pga-sl sb c2',0,0,116,84,gaD('pga-band',0,0,116,18)+gaD('pga-c',40,32,36,36)))
  +gaD('pga-pnl',128,6,66,112,gaD('pga-tab',4,4,26,14,'개체')+gaD('pga-tab t2',32,4,30,14,'페이지')
   +gaD('pga-op pga-pn2',4,26,58,34,'<span class="pga-lb" style="left:0;top:0">전환</span>'+gaD('pga-sel s1',0,14,58,16,'<span class="pga-st">없음</span> ▾'))
   +gaD('pga-pop pga-ls',4,58,58,52,gaD('pga-row',3,3,52,14,'없음')+gaD('pga-row r2',3,19,52,14,'밀기')+gaD('pga-row',3,35,52,14,'사라지기'))),
  s:[['m','.t2'],['c'],['+','.t2','hot',0],['+','.pga-pn2'],['m','.s1'],['c'],['+','.pga-ls'],['m','.r2'],['c'],['-','.pga-ls'],['t','.pga-st','밀기',300],['+','.pga-stg','go',1100]]},
 undo:{h:gaBar(gaB('k1',6,'↶')+gaB('k2',28,'↷'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-sh pga-op on',60,14,64,40)+gaToast(32,64,120,'<span class="pga-tt"></span>')),
  s:[['w',300],['-','.pga-sh','on',0],['t','.pga-tt','앗, 지워졌어요',0],['+','.pga-tst',700],['-','.pga-tst'],['m','.k1'],['c'],['+','.pga-sh'],['t','.pga-tt','실행 취소 ↶',0],['+','.pga-tst',900],['-','.pga-tst'],['m','.k2'],['c'],['-','.pga-sh','on',0],['t','.pga-tt','다시 실행 ↷',0],['+','.pga-tst',900]]},
 save:{h:gaBar(gaB('k1',146,'저장 ▾'))
  +gaD('pga-sl',8,28,184,90,gaLn(14,16,80)+gaLn(14,28,60)+gaD('pga-op pga-file',22,34,34,42,'<span>HTML</span>')+gaToast(70,64,100,'저장했어요 · Ctrl+S'))
  +gaD('pga-pop pga-mn',86,22,108,58,gaD('pga-row r1',4,4,100,16,'HTML 저장 <small>Ctrl+S</small>')+gaD('pga-row',4,21,100,16,'PPT 저장')+gaD('pga-row',4,38,100,16,'인쇄 · PDF')),
  s:[['m','.k1'],['c'],['+','.pga-mn'],['m','.r1'],['c'],['-','.pga-mn'],['+','.pga-file'],['+','.pga-tst',1000]]},
 present:{h:gaBar(gaB('k1',150,'▶ 발표'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-band',0,0,184,20)+gaLn(14,32,100)+gaLn(14,44,80))
  +gaD('pga-full',0,0,200,124,gaD('pga-stg',20,10,160,104,gaD('pga-sl sa',0,0,160,104,gaD('pga-band',0,0,160,22)+gaLn(14,36,110)+gaLn(14,50,80))+gaD('pga-sl sb c2',0,0,160,104,gaD('pga-band',0,0,160,22)+gaD('pga-c',60,40,40,40)))+gaD('pga-key',172,100,22,16,'→'))
  +gaD('pga-a pga-out',214,140,0,0),
  s:[['m','.k1'],['c'],['+','.pga-full',0],['m','.pga-out',600],['w',300],['+','.pga-key','hit',0],['+','.pga-stg','go',260],['-','.pga-key','hit',1300]]}};
const PC_GA_CUR='<i class="pga-cur" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4.5 2.5 19 11.6l-6.4 1.5 3.6 7.3-2.9 1.4-3.5-7.4-4.8 4.4z"/></svg></i>';
function pcGA(box){const sc=PC_GA[box?.dataset.ga];if(!sc)return;const run=String(++PC_GA_RUN);box.dataset.run=run;
 const rm=matchMedia('(prefers-reduced-motion: reduce)').matches,alive=()=>box.isConnected&&box.dataset.run===run;
 const wait=ms=>rm||!ms?Promise.resolve():new Promise(r=>setTimeout(r,ms)),q=s=>box.querySelector(s);let last=null;
 const put=(x,y)=>{const c=q('.pga-cur');if(c)c.style.transform=`translate(${Math.round(x)}px,${Math.round(y)}px)`;};
 const to=el=>{const b=box.getBoundingClientRect(),r=el.getBoundingClientRect(),k=box.offsetWidth/(b.width||1);put((r.left-b.left+r.width/2)*k,(r.top-b.top+r.height*.6)*k);};
 const reset=()=>{box.innerHTML=sc.h+PC_GA_CUR;put(168,104);}; // 새로 그린 요소는 첫 모습이라 전환 없이 처음 장면으로
 const play=async()=>{reset();await wait(500);
  for(const [op,a,b,ms] of sc.s){if(!alive())return false;const el=a&&typeof a==='string'&&op!=='w'?q(a):null,cur=q('.pga-cur');
   if(op==='m'){if(rm)continue;if(el){last=el;to(el);}await wait(b??650);}
   else if(op==='s'){if(el)el.style.cssText+=';'+b;await wait(ms??0);}
   else if(op==='c'){if(rm)continue;cur?.classList.add('dn','ck');last?.classList.add('hit');await wait(220);cur?.classList.remove('dn');await wait(260);cur?.classList.remove('ck');last?.classList.remove('hit');}
   else if(op==='d'){cur?.classList.add('dn');await wait(160);}
   else if(op==='u'){cur?.classList.remove('dn');await wait(200);}
   else if(op==='+'||op==='-'){const c=typeof b==='string'?b:'on',t=typeof b==='number'?b:ms;el?.classList.toggle(c,op==='+');await wait(t??(op==='+'?320:200));}
   else if(op==='t'){if(el)el.textContent=b;await wait(ms??200);}
   else if(op==='k'){for(let i=1;i<=b.length;i++){if(!alive())return false;if(el)el.textContent=b.slice(0,i);await wait(240);}await wait(200);}
   else if(op==='w')await wait(a);}
  return alive();};
 if(rm){box.classList.add('pga-rm');play();return;} // 동작 줄이기: 기다림·마우스 없이 끝 장면만(그리기 전에 모두 바뀌어 전환도 없음)
 (async()=>{while(await play()){await wait(1700);if(!alive())return;}})().catch(e=>console.warn('guide art',e));}
let PC_GD=null; /*pc-v12560 사용법: 실제 동작으로 보여 주기*/"""
R("let PC_GD=null; /*pc-v12560 사용법: 실제 동작으로 보여 주기*/", GA)

# ── 3) 카드: 그림 | 설명 두 칸 ──
R("""<h3>${s.title}</h3><p>${s.body.replace('{N}',pcTplCount()||'여러')}</p>${s.thumbs?'<div class="pc-guide-tpls"></div>':''}${s.ex?`<div class="rv-guide-ex">${s.ex}</div>`:''}""",
  """<div class="pc-guide-main">${s.ga?`<div class="pc-ga" data-ga="${s.ga}" aria-hidden="true"></div>`:''}<div class="pc-guide-txt"><h3>${s.title}</h3><p>${s.body.replace('{N}',pcTplCount()||'여러')}</p>${s.ex?`<div class="rv-guide-ex">${s.ex}</div>`:''}</div></div>${s.thumbs?'<div class="pc-guide-tpls"></div>':''}""")
R("function guideCard(html){const root=document.querySelector('.rv-guide');if(!root)return;root.querySelector('.rv-guide-card').innerHTML=html;{const tb=root.querySelector('.pc-guide-tpls');if(tb)pcGuideThumbs(tb);}",
  "function guideCard(html){const root=document.querySelector('.rv-guide');if(!root)return;const card=root.querySelector('.rv-guide-card');card.innerHTML=html;{const tb=root.querySelector('.pc-guide-tpls');if(tb)pcGuideThumbs(tb);}{const ga=card.querySelector('.pc-ga');card.classList.toggle('pc-ga-card',!!ga);if(ga)pcGA(ga);}")

# ── 4) CSS: 사용법 구역(v12.56 '▶ 해 보기' 규칙 자리) ──
R(""".rv-guide-actions button{white-space:nowrap}.rv-guide-actions .pc-guide-try{flex:none;margin:0 8px 0 auto;background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}/* v12.56 사용법 '▶ 해 보기' */""",
  """.rv-guide-actions button{white-space:nowrap}.rv-guide-actions .pc-guide-try{flex:none;margin:0 8px 0 auto;background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}/* v12.56 사용법 '▶ 해 보기' */
/* v12.57 사용법 카드 안 움직이는 그림(.pc-ga): 그림 | 설명 두 칸 */
.rv-guide-card.pc-ga-card{width:min(600px,94vw)}
.rv-guide-card.pc-ga-card .pc-guide-tpls{grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
.pc-guide-main{display:flex;gap:16px;align-items:flex-start}
.pc-guide-txt{flex:1;min-width:0}
.pc-ga{position:relative;flex:none;width:200px;height:124px;margin-top:2px;border-radius:10px;background:#E9EEF5;border:1px solid #D6DEE8;overflow:hidden;font:700 9.5px/1.2 Pretendard,"Malgun Gothic",sans-serif;color:#1E3A5F;letter-spacing:-.02em;user-select:none;pointer-events:none;--bd:#94A3B8;--ez:cubic-bezier(.45,.05,.25,1)}
.pc-ga div{position:absolute;box-sizing:border-box}
.pc-ga .pga-bar{background:#fff;border-bottom:1px solid #D6DEE8}
.pc-ga .pga-b{height:16px;padding:0 6px;line-height:14px;border-radius:4px;background:#EEF2F7;border:1px solid #D6DEE8;white-space:nowrap;transition:background .15s,border-color .15s}
.pc-ga .hit,.pc-ga .pga-b.hit,.pc-ga .pga-row.hit{background:#DBEAFE;border-color:#60A5FA}
.pc-ga .pga-sl{background:#fff;border-radius:3px;box-shadow:0 1px 3px rgba(15,39,64,.18);overflow:hidden;transition:background-color .6s}
.pc-ga .pga-band{background:var(--bd);transition:background-color .5s}
.pc-ga .c1{--bd:#3B82F6}.pc-ga .c2{--bd:#F59E0B}.pc-ga .c3{--bd:#10B981}
.pc-ga .pga-ln{height:4px;border-radius:2px;background:#CBD5E1}
.pc-ga .pga-lb,.pc-ga .pga-cap{position:absolute;white-space:nowrap}
.pc-ga .pga-cap{left:7px;top:5px;color:#475569;font-size:9px}
.pc-ga .pga-pop{z-index:3;background:#fff;border:1px solid #CBD5E1;border-radius:6px;box-shadow:0 6px 16px rgba(15,39,64,.2);opacity:0;transform:translateY(4px) scale(.96);transition:opacity .22s,transform .22s}
.pc-ga .pga-pop.on{opacity:1;transform:none}
.pc-ga .pga-op{opacity:0;transition:opacity .3s}
.pc-ga .pga-op.on{opacity:1}
.pc-ga .pga-row{display:flex;align-items:center;gap:3px;padding:0 5px;border-radius:4px;border:1px solid transparent;white-space:nowrap}
.pc-ga .pga-row i{display:inline-block;width:7px;height:7px;border-radius:50%}
.pc-ga .pga-row small{margin-left:auto;color:#64748B;font-size:8.5px}
.pc-ga .pga-pnl{background:#fff;border:1px solid #D6DEE8;border-radius:6px}
.pc-ga .pga-tab{text-align:center;line-height:12px;border-radius:4px;border:1px solid #D6DEE8;background:#F1F5F9;font-size:8.5px}
.pc-ga .pga-tab.hot{background:#1D4ED8;border-color:#1D4ED8;color:#fff}
.pc-ga .pga-sel,.pc-ga .pga-in{background:#fff;border:1px solid #CBD5E1;border-radius:4px;padding:0 6px;line-height:14px;white-space:nowrap}
.pc-ga .pga-in.foc{border-color:#2563EB;box-shadow:0 0 0 2px #BFDBFE}
.pc-ga .pga-in .pga-ph{color:#94A3B8;font-weight:500}.pc-ga .pga-in.foc .pga-ph{display:none}
.pc-ga .pga-ty::after{content:"";display:inline-block;width:1px;height:9px;margin-left:1px;background:#1E3A5F;vertical-align:-1px}
.pc-ga .pga-a{width:0;height:0}
.pc-ga .pga-cur{position:absolute;left:0;top:0;z-index:6;width:18px;height:18px;margin:-2px 0 0 -3px;transition:transform .6s var(--ez);filter:drop-shadow(0 2px 3px rgba(0,0,0,.4))}
.pc-ga .pga-cur svg{display:block;width:18px;height:18px;fill:#fff;stroke:#0F2740;stroke-width:1.6;stroke-linejoin:round;transform-origin:3px 2px;transition:transform .12s}
.pc-ga .pga-cur.dn svg{transform:scale(.82)}
.pc-ga .pga-cur::after{content:"";position:absolute;left:-9px;top:-10px;width:22px;height:22px;border-radius:50%;border:2px solid #F59E0B;opacity:0}
.pc-ga .pga-cur.ck::after{animation:pga-ring .45s ease-out}
.pc-ga.pga-rm .pga-cur{display:none}
@keyframes pga-ring{0%{opacity:1;transform:scale(.3)}100%{opacity:0;transform:scale(1.3)}}
.pc-ga .pga-pg,.pc-ga .pga-tl{background:#fff;border:1px solid #CBD5E1;border-radius:3px;overflow:hidden}
.pc-ga .pga-tl.sel{outline:2px solid #2563EB;outline-offset:1px}
.pc-ga .pga-new{transform:translateY(-6px);transition:opacity .3s,transform .3s}.pc-ga .pga-new.on{transform:none;outline:2px solid #F59E0B}
.pc-ga .pga-tx{font-size:15px;line-height:24px;text-align:center;font-weight:600;border:1px dashed transparent;transition:color .3s,font-weight .3s}
.pc-ga .pga-tx.sel{border-color:#2563EB}.pc-ga .pga-tx.bold{font-weight:900}.pc-ga .pga-tx.blue{color:#2563EB}
.pc-ga .pga-qb{display:flex;align-items:center;gap:2px;padding:0 3px}
.pc-ga .pga-qb span{position:relative;flex:1;height:16px;line-height:16px;text-align:center;border-radius:3px;font-size:10px}
.pc-ga .pga-qb em{position:absolute;left:25%;right:25%;bottom:1px;height:2px;background:#2563EB}
.pc-ga .pga-more{line-height:15px;padding:0 6px;font-size:9px;white-space:nowrap;color:#1D4ED8}
.pc-ga .pga-sh{background:#60A5FA;border:1.5px solid #1D4ED8;border-radius:6px;transition:left .6s var(--ez),top .6s var(--ez),width .6s var(--ez),height .6s var(--ez),transform .6s var(--ez),opacity .3s}
.pc-ga .pga-sh.rot{transform:rotate(25deg)}
.pc-ga .pga-sh.sel{outline:1px solid #2563EB;outline-offset:2px}
.pc-ga .pga-hd{width:8px;height:8px;background:#fff;border:1.5px solid #2563EB;border-radius:2px}
.pc-ga .pga-hd.hd1{right:-6px;bottom:-6px}
.pc-ga .pga-hd.hd2{left:50%;top:-16px;margin-left:-4px;border-radius:50%}
.pc-ga .pga-sl.fade .pga-sh{opacity:.35}
.pc-ga .pga-rw{line-height:14px;white-space:nowrap}.pc-ga .pga-rw b{color:#2563EB;margin-left:4px}
.pc-ga .pga-rg{padding:2px 2px 0;border-radius:5px;outline:2px solid transparent;transition:outline-color .3s}
.pc-ga .pga-rg.glow{outline-color:#F59E0B;background:#FFFBEB}
.pc-ga .pga-trk{background:#CBD5E1;border-radius:2px}
.pc-ga .pga-knob{border-radius:50%;background:#2563EB;border:2px solid #fff;box-shadow:0 0 0 1px #2563EB;transition:left .6s var(--ez)}
.pc-ga .pga-sw{border:1px solid #94A3B8;border-radius:3px;background:#fff;transition:background .3s}.pc-ga .pga-sw.y{background:#FEF3C7}
.pc-ga .pga-dot{border-radius:50%;border:1px solid #94A3B8}
.pc-ga .pga-sl.bgy{background:#FEF3C7}
.pc-ga .pga-th{--t1:#1D4ED8;--t2:#38BDF8}.pc-ga .pga-th.th3{--t1:#C2410C;--t2:#FBBF24}
.pc-ga .pga-th .pga-band,.pc-ga .pga-th .pga-r{background:var(--t1);transition:background-color .6s}
.pc-ga .pga-c{border-radius:50%;background:var(--t2,#F59E0B);transition:background-color .6s}
.pc-ga .pga-r{border-radius:4px}
.pc-ga .pga-img{border-radius:4px;background:linear-gradient(#BAE6FD,#E0F2FE);overflow:hidden;transition:left .7s var(--ez)}
.pc-ga .pga-mt{background:#22C55E;clip-path:polygon(0 100%,40% 20%,62% 60%,78% 40%,100% 100%)}
.pc-ga .pga-txb{transition:left .7s var(--ez)}
.pc-ga .pga-lk{line-height:24px;text-align:center;font-size:13px;border:1px solid #2563EB;border-radius:3px;transition:left .6s var(--ez),top .6s var(--ez)}
.pc-ga .pga-lk.shk{animation:pga-shk .4s 2}
@keyframes pga-shk{25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}
.pc-ga .pga-lock{top:-8px;right:-8px;padding:0 4px;line-height:13px;border-radius:7px;background:#DC2626;color:#fff;font-size:8.5px;transition:background .3s}
.pc-ga .pga-lock::after{content:"잠김"}.pc-ga .pga-lock.open{background:#94A3B8}.pc-ga .pga-lock.open::after{content:"풀림"}
.pc-ga .pga-tst{line-height:16px;text-align:center;background:#0F2740;border-color:#0F2740;color:#fff;font-size:9px;white-space:nowrap}
.pc-ga .pga-tb{display:inline-block;margin-left:4px;padding:0 6px;border-radius:3px;background:#F59E0B;color:#3B2300;line-height:13px}
.pc-ga .pga-tbl{border:1px solid #64748B;background:linear-gradient(#DBEAFE,#DBEAFE) 0 0/100% 14px no-repeat,repeating-linear-gradient(90deg,transparent 0 21px,#94A3B8 21px 22px),repeating-linear-gradient(transparent 0 13px,#94A3B8 13px 14px);transition:width .4s var(--ez),opacity .3s}
.pc-ga .pga-tbl.sel{outline:1px solid #2563EB;outline-offset:2px}
.pc-ga .pga-tp .pga-rw b{cursor:default}
.pc-ga .pga-vid{border-radius:4px;background:#1E293B}
.pc-ga .pga-play{border-radius:50%;background:rgba(255,255,255,.9);color:#1E293B;text-align:center;line-height:24px;font-size:10px;transition:opacity .3s}
.pc-ga .pga-vid.play .pga-play{opacity:0}
.pc-ga .pga-prog{border-radius:2px;background:#475569;overflow:hidden}
.pc-ga .pga-fill{background:#F59E0B;transform:scaleX(0);transform-origin:left;transition:transform 1.8s linear}
.pc-ga .pga-vid.play .pga-fill{transform:none}
.pc-ga .pga-stg{overflow:hidden;border-radius:3px}
.pc-ga .pga-stg .sa,.pc-ga .pga-stg .sb{transition:transform .7s var(--ez)}
.pc-ga .pga-stg .sb{transform:translateX(102%)}.pc-ga .pga-stg.go .sa{transform:translateX(-102%)}.pc-ga .pga-stg.go .sb{transform:none}
.pc-ga .pga-file{border-radius:3px 9px 3px 3px;background:#fff;border:1.5px solid #2563EB;transform:translateY(-10px);transition:opacity .3s,transform .4s var(--ez)}
.pc-ga .pga-file.on{transform:none}
.pc-ga .pga-file span{position:absolute;left:2px;right:2px;bottom:5px;border-radius:2px;background:#2563EB;color:#fff;font-size:7.5px;text-align:center;line-height:11px}
.pc-ga .pga-full{z-index:4;background:#0B1220;opacity:0;transform:scale(.15);transform-origin:88% 8%;transition:opacity .35s,transform .5s var(--ez)}
.pc-ga .pga-full.on{opacity:1;transform:none}
.pc-ga .pga-key{line-height:14px;text-align:center;border-radius:3px;background:#E2E8F0;color:#0F2740;box-shadow:0 2px 0 #94A3B8;font-size:10px;transition:transform .1s,box-shadow .1s}
.pc-ga .pga-key.hit{transform:translateY(2px);box-shadow:none;background:#FCD34D}""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.56.0 · 한 기능 한 자리';", "const BUILD_VERSION='PageCraft v12.57.0 · 사용법 움직이는 그림';")
R('Jungmin Jo · PageCraft v12.56.0</span>', 'Jungmin Jo · PageCraft v12.57.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
