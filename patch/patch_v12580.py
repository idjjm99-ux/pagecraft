"""PageCraft v12.58.0 — 사용법 그림에 실제 단추 · 위치 지도
기준: v12.57.0 Lite.
 1) 사용법 그림 위 줄 = 실제 화면 단추를 모양 그대로 옮겨 그림(계산된 모양·::before/::after까지 복사)
    마우스가 그 단추를 누르고, 아래 장면에서 결과가 보임. 단추가 화면에 없으면 v12.57 그림 그대로
    복사본은 아이디·data·class를 지워 찾기·단축키·이벤트와 안 섞임. 넓으면 188×52 안으로 줄여 넣음
 2) 제목 옆 위치 지도: 실제 화면 칸(머리줄·도구줄·페이지 목록·무대·오른쪽 칸)을 줄여 그리고 짚은 곳에 주황 점
Usage: python3 -I patch/patch_v12580.py <PageCraft_v12.57.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.57.0 · 사용법 움직이는 그림'" in html, 'needs v12.57.0'
assert 'pc-v12580' not in html, 'already patched'

# ── 1) 그림 모듈 통째로 바꿈(장면에 real 단추·대체 그림 pga-fb, 실제 단추 복사, 위치 지도) ──
A = "let PC_GA_RUN=0; /*pc-v12570"; B = "let PC_GD=null; /*pc-v12560"
assert html.count(A) == 1 and html.count(B) == 1
i = html.index(A); j = html.index(B, i)
GA = r"""let PC_GA_RUN=0; /*pc-v12570 사용법 카드 안 움직이는 그림 · pc-v12580 위 줄 = 실제 단추 복사, 제목 옆 위치 지도. 실제 문서는 안 건드림*/
const gaD=(c,l,t,w,h,x='',s='')=>`<div class="${c}" style="left:${l}px;top:${t}px${w==null?'':';width:'+w+'px'}${h==null?'':';height:'+h+'px'}${s?';'+s:''}">${x}</div>`;
const gaBar=x=>gaD('pga-bar',0,0,200,22,x),gaB=(c,l,x)=>gaD('pga-b '+c,l,3,null,null,x),gaLn=(l,t,w)=>gaD('pga-ln',l,t,w,4);
const gaToast=(l,t,w,x)=>gaD('pga-pop pga-tst',l,t,w,18,x);
// 장면: real = 위 줄에 그대로 옮겨 그릴 실제 단추(.pga-r0…), h = 그림(pga-fb = 실제 단추가 없을 때만 쓰는 대체), ra = 오른쪽 붙임
// s = 순서 [m 이동 / c 누름 / d·u 끌기 시작·끝 / + - 표시 켜고 끄기 / s 자리·크기 / t 글자 / k 한 글자씩 / v 값 / w 쉬기]
const PC_GA={
 addPage:{real:['.ribbon [data-action=template]','.ribbon [data-action=addPage]'],h:gaBar(gaB('k1',6,'＋ 페이지 추가')+gaB('',84,'양식 변경'))
  +gaD('pga-pl',6,28,30,90,gaD('pga-pg c1',0,0,30,21,gaD('pga-band',0,0,30,6))+gaD('pga-pg c3',0,25,30,21,gaD('pga-band',0,0,30,6))+gaD('pga-pg pga-op c2 pga-new',0,50,30,21,gaD('pga-band',0,0,30,6)))
  +gaD('pga-sl c1',42,28,152,90,gaD('pga-band',0,0,152,22)+gaLn(12,34,90)+gaLn(12,46,120)+gaLn(12,58,70))
  +gaD('pga-pop',42,25,152,62,'<span class="pga-cap">양식 고르기</span>'+gaD('pga-tl c1 t1',8,22,40,30,gaD('pga-band',0,0,40,9))+gaD('pga-tl c2 t2',56,22,40,30,gaD('pga-band',0,0,40,9))+gaD('pga-tl c3 t3',104,22,40,30,gaD('pga-band',0,0,40,9))),
  s:[['m','.pga-r1,.k1'],['c'],['+','.pga-pop'],['m','.t2'],['c'],['+','.t2','sel',380],['-','.pga-pop'],['+','.pga-new'],['-','.pga-sl','c1',0],['+','.pga-sl','c2',700]]},
 text:{real:['#quickBar [data-action=bold]','#quickBar [data-action=underline]','#quickBar .quick-colors','#quickBar [data-qb-more]'],h:gaD('pga-sl',8,8,184,108,gaD('pga-tx',36,54,112,26,'안녕하세요')
  +gaD('pga-pop pga-qb pga-fb',8,6,150,22,'<span>14</span><span class="q-b"><b>B</b></span><span class="q-u"><u>U</u></span><span class="q-a">A<em></em></span><span class="q-m">⋯</span>')
  +gaD('pga-pop pga-more',56,30,118,17,'글꼴 · 그라데이션 · 기호')),
  s:[['m','.pga-tx'],['c'],['+','.pga-tx','sel',0],['+','.pga-qb'],['m','.pga-r0,.q-b'],['c'],['+','.pga-tx','bold'],['m','.pga-r2,.q-a'],['c'],['+','.pga-tx','blue'],['m','.pga-r3,.q-m'],['c'],['+','.pga-more','on',800]]},
 find:{real:['#pcFindInput'],h:gaBar(gaD('pga-in',6,3,110,16,'<span class="pga-ph">⌕ 설정 찾기</span><span class="pga-ty"></span>'))
  +gaD('pga-sl',6,66,110,52,gaD('pga-sh',30,10,50,30))
  +gaD('pga-pnl',122,26,72,92,'<span class="pga-cap">상세 설정</span>'+gaD('pga-rw',6,20,60,14,'테두리')+gaD('pga-rg',4,42,64,30,'배경 투명도'+gaD('pga-trk',4,20,54,3,gaD('pga-knob',50,-4,10,10)+gaD('pga-a ka',23,1,0,0))))
  +gaD('pga-pop pga-ls',6,22,110,40,gaD('pga-row r1',4,4,102,15,'배경 투명도')+gaD('pga-row',4,21,102,15,'글자 투명도')),
  s:[['m','.pga-r0,.pga-in'],['c'],['+','.pga-r0,.pga-in','foc',0],['k','.pga-r0,.pga-ty','투명'],['+','.pga-ls'],['m','.r1'],['c'],['-','.pga-ls'],['+','.pga-rg','glow'],['m','.pga-knob'],['d'],['s','.pga-knob','left:18px'],['+','.pga-sl','fade',0],['m','.ka'],['u'],['w',600]]},
 shape:{real:['.ribbon [data-action=insert]','.ribbon [data-action=insertChart]'],h:gaBar(gaB('k1',6,'도형')+gaB('',38,'글상자')+gaB('',80,'그림'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-sh pga-op sel',24,30,50,30,'<div class="pga-hd hd1"></div><div class="pga-hd hd2"></div>')+gaD('pga-a a1',109,53,0,0)+gaD('pga-a a2',158,80,0,0)+gaD('pga-a a3',134,31,0,0)),
  s:[['m','.pga-r0,.k1'],['c'],['+','.pga-sh'],['m','.pga-sh'],['d'],['s','.pga-sh','left:84px;top:38px'],['m','.a1',700],['u'],['m','.hd1'],['d'],['s','.pga-sh','width:74px;height:42px'],['m','.a2',700],['u'],['m','.hd2'],['d'],['+','.pga-sh','rot',0],['m','.a3',700],['u'],['w',500]]},
 bg:{real:[()=>gLabel('페이지 배경')],h:gaBar('<span class="pga-lb" style="left:6px;top:5px">페이지 배경</span>'+gaD('pga-sw',62,4,14,14))
  +gaD('pga-sl',8,30,184,88,gaD('pga-sh',96,20,64,40)+gaLn(14,22,64)+gaLn(14,34,50)+gaLn(14,46,70))
  +gaD('pga-pop pga-pal',46,22,96,22,gaD('pga-dot',6,5,12,12,'','background:#fff')+gaD('pga-dot',24,5,12,12,'','background:#E0F2FE')+gaD('pga-dot d3',42,5,12,12,'','background:#FEF3C7')+gaD('pga-dot',60,5,12,12,'','background:#DCFCE7')+gaD('pga-dot',78,5,12,12,'','background:#FCE7F3')),
  s:[['m','.pga-r0 input,.pga-sw'],['c'],['+','.pga-pal'],['m','.d3'],['c'],['-','.pga-pal'],['+','.pga-sw','y',0],['v','.pga-r0','#FEF3C7'],['+','.pga-sl','bgy',900]]},
 theme:{real:['#themeSelect'],h:gaBar(gaD('pga-sel',6,3,92,16,'<span class="pga-st">테마: 바다</span> ▾'))
  +gaD('pga-sl pga-th',8,28,184,90,gaD('pga-band',0,0,184,20)+gaD('pga-c',16,32,36,36)+gaD('pga-r',66,36,50,28)+gaLn(128,36,44)+gaLn(128,48,34)+gaLn(128,60,40))
  +gaD('pga-pop pga-ls',6,22,92,60,gaD('pga-row',4,4,84,16,'<i style="background:#1D4ED8"></i><i style="background:#38BDF8"></i>바다')+gaD('pga-row',4,22,84,16,'<i style="background:#15803D"></i><i style="background:#A3E635"></i>숲')+gaD('pga-row r3',4,40,84,16,'<i style="background:#C2410C"></i><i style="background:#FBBF24"></i>노을')),
  s:[['m','.pga-r0,.pga-sel'],['c'],['+','.pga-ls'],['m','.r3'],['c'],['-','.pga-ls'],['t','.pga-st','테마: 노을',0],['t','.pga-r0','노을',0],['+','.pga-th','th3',1000]]},
 swap:{real:['#inspectorTabs'],h:gaD('pga-sl',6,20,116,84,gaD('pga-img',8,12,48,60,gaD('pga-mt',8,30,32,22))+gaD('pga-txb',62,16,46,56,gaLn(0,0,46)+gaLn(0,12,38)+gaLn(0,24,44)+gaLn(0,36,30)))
  +gaD('pga-pnl',128,6,66,112,gaD('pga-tab pga-fb',4,4,26,14,'개체')+gaD('pga-tab t2 pga-fb',32,4,30,14,'페이지')+gaD('pga-op pga-pn2',4,26,58,20,gaD('pga-b k2',0,0,null,null,'⇄ 좌우 교환'))),
  s:[['m','.pga-r0 [data-tab=page],.t2'],['c'],['+','.t2','hot',0],['+','.pga-pn2'],['m','.k2'],['c'],['s','.pga-img','left:60px'],['s','.pga-txb','left:8px',1000]]},
 lock:{real:['#quickBar [data-action=locked]','.ribbon [data-action=pageLockMenu]'],h:gaD('pga-sl',8,8,184,108,gaD('pga-lk',30,22,110,26,'제목 글씨<div class="pga-lock"></div>')+gaD('pga-a a1',118,44,0,0)+gaD('pga-a a2',105,62,0,0)
  +gaToast(22,82,140,'잠긴 개체예요 <span class="pga-tb">풀기</span>')),
  s:[['m','.pga-lk'],['d'],['+','.pga-lk','shk',0],['m','.a1',500],['u'],['-','.pga-lk','shk',0],['+','.pga-tst'],['m','.pga-tb'],['c'],['+','.pga-lock','open'],['-','.pga-tst'],['m','.pga-lk'],['d'],['s','.pga-lk','left:50px;top:49px'],['m','.a2',700],['u'],['m','.pga-r1'],['c'],['w',700]]},
 table:{real:['.ribbon [data-action=insertChart]','.ribbon [data-action=insertTable]'],h:gaBar(gaB('k1',6,'표')+gaB('',28,'그래프'))
  +gaD('pga-sl',8,28,118,90,gaD('pga-op pga-tbl',10,14,66,43))
  +gaD('pga-pop pga-pnl pga-tp',132,28,62,64,'<span class="pga-cap">칸 · 수치</span>'+gaD('pga-rw',4,20,54,16,'줄 3 <b>＋</b>')+gaD('pga-rw',4,40,54,16,'<span class="pga-cn">칸 3</span> <b class="p2">＋</b>')),
  s:[['m','.pga-r1,.k1'],['c'],['+','.pga-tbl'],['m','.pga-tbl'],['c'],['+','.pga-tbl','sel',0],['+','.pga-tp'],['m','.p2'],['c'],['s','.pga-tbl','width:88px'],['t','.pga-cn','칸 4',900]]},
 media:{real:['.ribbon [data-action=media]','.header-actions [data-action=previewCurrentVideo]'],h:gaBar(gaB('k1',6,'미디어')+gaB('k2',112,'▶ 영상 확인'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-op pga-vid',30,10,110,64,gaD('pga-play',43,20,24,24,'▶')+gaD('pga-prog',8,54,94,4,gaD('pga-fill',0,0,94,4)))),
  s:[['m','.pga-r0,.k1'],['c'],['+','.pga-vid'],['m','.pga-r1,.k2'],['c'],['+','.pga-vid','play',2100]]},
 trans:{real:['#inspectorTabs'],h:gaD('pga-stg',6,20,116,84,gaD('pga-sl sa',0,0,116,84,gaD('pga-band',0,0,116,18)+gaLn(10,30,80)+gaLn(10,42,60))+gaD('pga-sl sb c2',0,0,116,84,gaD('pga-band',0,0,116,18)+gaD('pga-c',40,32,36,36)))
  +gaD('pga-pnl',128,6,66,112,gaD('pga-tab pga-fb',4,4,26,14,'개체')+gaD('pga-tab t2 pga-fb',32,4,30,14,'페이지')
   +gaD('pga-op pga-pn2',4,26,58,34,'<span class="pga-lb" style="left:0;top:0">전환</span>'+gaD('pga-sel s1',0,14,58,16,'<span class="pga-st">없음</span> ▾'))
   +gaD('pga-pop pga-ls',4,58,58,52,gaD('pga-row',3,3,52,14,'없음')+gaD('pga-row r2',3,19,52,14,'밀기')+gaD('pga-row',3,35,52,14,'사라지기'))),
  s:[['m','.pga-r0 [data-tab=page],.t2'],['c'],['+','.t2','hot',0],['+','.pga-pn2'],['m','.s1'],['c'],['+','.pga-ls'],['m','.r2'],['c'],['-','.pga-ls'],['t','.pga-st','밀기',300],['+','.pga-stg','go',1100]]},
 undo:{real:['.ribbon [data-action=undo]','.ribbon [data-action=redo]'],h:gaBar(gaB('k1',6,'↶')+gaB('k2',28,'↷'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-sh pga-op on',60,14,64,40)+gaToast(32,64,120,'<span class="pga-tt"></span>')),
  s:[['w',300],['-','.pga-sh','on',0],['t','.pga-tt','앗, 지워졌어요',0],['+','.pga-tst',700],['-','.pga-tst'],['m','.pga-r0,.k1'],['c'],['+','.pga-sh'],['t','.pga-tt','실행 취소 ↶',0],['+','.pga-tst',900],['-','.pga-tst'],['m','.pga-r1,.k2'],['c'],['-','.pga-sh','on',0],['t','.pga-tt','다시 실행 ↷',0],['+','.pga-tst',900]]},
 save:{real:['#pcSaveMenu .pc-save-toggle'],ra:1,h:gaBar(gaB('k1',146,'저장 ▾'))
  +gaD('pga-sl',8,28,184,90,gaLn(14,16,80)+gaLn(14,28,60)+gaD('pga-op pga-file',22,34,34,42,'<span>HTML</span>')+gaToast(70,64,100,'저장했어요 · Ctrl+S'))
  +gaD('pga-pop pga-mn',86,22,108,58,gaD('pga-row r1',4,4,100,16,'HTML 저장 <small>Ctrl+S</small>')+gaD('pga-row',4,21,100,16,'PPT 저장')+gaD('pga-row',4,38,100,16,'인쇄 · PDF')),
  s:[['m','.pga-r0,.k1'],['c'],['+','.pga-mn'],['m','.r1'],['c'],['-','.pga-mn'],['+','.pga-file'],['+','.pga-tst',1000]]},
 present:{real:['.header-actions [data-action=present]'],ra:1,h:gaBar(gaB('k1',150,'▶ 발표'))
  +gaD('pga-sl',8,28,184,90,gaD('pga-band',0,0,184,20)+gaLn(14,32,100)+gaLn(14,44,80))
  +gaD('pga-full',0,0,200,124,gaD('pga-stg',20,10,160,104,gaD('pga-sl sa',0,0,160,104,gaD('pga-band',0,0,160,22)+gaLn(14,36,110)+gaLn(14,50,80))+gaD('pga-sl sb c2',0,0,160,104,gaD('pga-band',0,0,160,22)+gaD('pga-c',60,40,40,40)))+gaD('pga-key',172,100,22,16,'→'))
  +gaD('pga-a pga-out',214,140,0,0),
  s:[['m','.pga-r0,.k1'],['c'],['+','.pga-full',0],['m','.pga-out',600],['w',300],['+','.pga-key','hit',0],['+','.pga-stg','go',260],['-','.pga-key','hit',1300]]}};
function gaClone(src){ /*실제 단추를 계산된 모양 그대로 복사(아이디·data·class 지움 → 찾기·단축키·이벤트와 안 섞임)*/
 const c=src.cloneNode(true),A=[src,...src.querySelectorAll('*')],B=[c,...c.querySelectorAll('*')];
 A.forEach((e,i)=>{const d=B[i],cs=getComputedStyle(e);let t='';for(const k of cs){if(/^(transition|animation|cursor|pointer-events|will-change|outline)/.test(k))continue;t+=k+':'+cs.getPropertyValue(k)+';';}
  for(const a of [...d.attributes])if(!/^(data-tab|type|placeholder|value|viewBox|d|fill|stroke|points|cx|cy|r|x|y|x1|x2|y1|y2|rx|ry|width|height|xmlns|transform|stroke-width|stroke-linecap|stroke-linejoin|fill-rule|clip-rule)$/.test(a.name))d.removeAttribute(a.name);
  if(e.dataset.inspectorTab)d.dataset.tab=e.dataset.inspectorTab;
  for(const ps of ['::before','::after']){const q=getComputedStyle(e,ps),ct=q.content;if(!ct||ct==='none'||ct==='normal')continue;const x=document.createElement('span');let u='';
   for(const k of q){if(/^(transition|animation|content)/.test(k))continue;u+=k+':'+q.getPropertyValue(k)+';';}x.setAttribute('style',u);x.textContent=/^["']/.test(ct)?ct.slice(1,-1):'';ps==='::before'?d.prepend(x):d.append(x);}
  d.setAttribute('style',t);if(e.matches('input'))d.setAttribute('value',e.value);if(e.matches('option'))e.selected?d.setAttribute('selected',''):d.removeAttribute('selected');});
 c.setAttribute('tabindex','-1');c.style.position='relative';c.style.inset='auto';c.style.margin='0';c.style.flex='none';return c;}
function gaReal(sc,box){if(!sc.real)return null;const row=document.createElement('div'),inner=document.createElement('div');row.className='pga-strip'+(sc.ra?' pga-ra':'');inner.className='pga-row';row.append(inner);
 for(let i=0;i<sc.real.length;i++){const e=gq(sc.real[i]);if(!e||!e.getClientRects().length||getComputedStyle(e).visibility==='hidden')return null;const w=document.createElement('span');w.className='pga-rw pga-r'+i;w.append(gaClone(e));inner.append(w);}
 box.append(row);const W=inner.offsetWidth,H=inner.offsetHeight,k=Math.min(1,188/W,52/H);row.remove(); // 넓으면 줄여 넣음(188×52 안)
 inner.style.width=W+'px';inner.style.height=H+'px';inner.style.transform=`scale(${k.toFixed(3)})`;row.style.height=Math.round(H*k+10)+'px';return row;}
const PC_GA_CUR='<i class="pga-cur" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4.5 2.5 19 11.6l-6.4 1.5 3.6 7.3-2.9 1.4-3.5-7.4-4.8 4.4z"/></svg></i>';
function pcGA(box){const sc=PC_GA[box?.dataset.ga];if(!sc)return;const run=String(++PC_GA_RUN);box.dataset.run=run;let strip=null;
 const rm=matchMedia('(prefers-reduced-motion: reduce)').matches,alive=()=>box.isConnected&&box.dataset.run===run;
 const wait=ms=>rm||!ms?Promise.resolve():new Promise(r=>setTimeout(r,ms)),q=s=>box.querySelector(s);let last=null;
 const put=(x,y)=>{const c=q('.pga-cur');if(c)c.style.transform=`translate(${Math.round(x)}px,${Math.round(y)}px)`;};
 const to=el=>{const b=box.getBoundingClientRect(),r=el.getBoundingClientRect(),k=box.offsetWidth/(b.width||1);put((r.left-b.left+r.width/2)*k,(r.top-b.top+r.height*.6)*k);};
 const reset=()=>{box.innerHTML='';if(strip)box.append(strip.cloneNode(true)); // 새로 그린 요소는 첫 모습이라 전환 없이 처음 장면으로
  const v=document.createElement('div');v.className='pga-view'+(strip&&sc.h.includes('pga-bar')?' pga-crop':'');v.innerHTML='<div class="pga-scene">'+sc.h+'</div>';
  if(strip)v.querySelectorAll('.pga-fb').forEach(e=>e.remove());box.append(v);box.insertAdjacentHTML('beforeend',PC_GA_CUR);put(168,box.offsetHeight-20);};
 const play=async()=>{reset();await wait(500);
  for(const [op,a,b,ms] of sc.s){if(!alive())return false;const el=a&&typeof a==='string'&&op!=='w'?q(a):null,cur=q('.pga-cur');
   if(op==='m'){if(rm)continue;if(el){last=el;to(el);}await wait(b??650);}
   else if(op==='s'){if(el)el.style.cssText+=';'+b;await wait(ms??0);}
   else if(op==='c'){if(rm)continue;cur?.classList.add('dn','ck');last?.classList.add('hit');await wait(220);cur?.classList.remove('dn');await wait(260);cur?.classList.remove('ck');last?.classList.remove('hit');}
   else if(op==='d'){cur?.classList.add('dn');await wait(160);}
   else if(op==='u'){cur?.classList.remove('dn');await wait(200);}
   else if(op==='+'||op==='-'){const c=typeof b==='string'?b:'on',t=typeof b==='number'?b:ms;el?.classList.toggle(c,op==='+');await wait(t??(op==='+'?320:200));}
   else if(op==='t'){const se=el?.querySelector('select')||(el?.tagName==='SELECT'?el:null);if(se){const o=se.querySelector('[selected]')||se.options[0];if(o)o.textContent=b;}else if(el)el.textContent=b;await wait(ms??200);}
   else if(op==='v'){const i=el?.querySelector('input');if(i){i.setAttribute('value',b);i.value=b;}await wait(ms??0);}
   else if(op==='k'){const i=el?.querySelector('input');for(let n=1;n<=b.length;n++){if(!alive())return false;if(i)i.value=b.slice(0,n);else if(el)el.textContent=b.slice(0,n);await wait(240);}await wait(200);}
   else if(op==='w')await wait(a);}
  return alive();};
 const go=()=>{if(!alive())return;try{strip=gaReal(sc,box);}catch(e){strip=null;}
  if(rm){box.classList.add('pga-rm');play();return;} // 동작 줄이기: 기다림·마우스 없이 끝 장면만(그리기 전에 모두 바뀌어 전환도 없음)
  (async()=>{while(await play()){await wait(1700);if(!alive())return;}})().catch(e=>console.warn('guide art',e));};
 requestAnimationFrame(()=>requestAnimationFrame(go));} // 간편편집바 등 실제 단추가 자리 잡은 뒤 옮겨 그림
function pcGuideMap(r){const m=document.querySelector('.rv-guide-card .pc-guide-map');if(!m)return; /*pc-v12570 화면 위치 지도: 실제 화면 칸 그대로 줄여 그리고 짚은 곳에 점*/
 const k=72/innerWidth,f=v=>(v*k).toFixed(1)+'px',bx=(e,c='')=>{const q=e&&e.getClientRects().length?e.getBoundingClientRect():null;return q?`<i class="${c}" style="left:${f(q.left)};top:${f(q.top)};width:${f(q.width)};height:${f(q.height)}"></i>`:'';};
 m.style.height=Math.round(innerHeight*k)+'px';
 let h=bx($('.app-header'))+bx($('.ribbon'))+bx($('#pageList'))+bx($('#stageViewport'))+bx($('.right-pane'));
 if(r)h+=`<i class="pc-map-hit" style="left:${f(r.left)};top:${f(r.top)};width:${f(r.right-r.left)};height:${f(r.bottom-r.top)}"></i><b style="left:${f((r.left+r.right)/2)};top:${f((r.top+r.bottom)/2)}"></b>`;m.innerHTML=h;}
"""
html = html[:i] + GA + html[j:]

# ── 2) 카드: 제목 옆 위치 지도, 짚는 자리 계산마다 갱신 ──
R('<div class="pc-guide-txt"><h3>${s.title}</h3>', """<div class="pc-guide-txt"><div class="pc-guide-hd">${s.ga?'<div class="pc-guide-map" aria-hidden="true"></div>':''}<h3>${s.title}</h3></div>""")
R(" pcGuideDock(card);}\nfunction pcGuideDock(card){", " pcGuideDock(card);pcGuideMap(r);}\nfunction pcGuideDock(card){")

# ── 3) CSS: 사용법 그림 구역 ──
R(".pc-ga{position:relative;flex:none;width:200px;height:124px;", ".pc-ga{position:relative;flex:none;width:200px;")
R(".pc-ga div{position:absolute;box-sizing:border-box}\n", """.pc-ga div{position:absolute;box-sizing:border-box}
.pc-ga .pga-strip{position:relative;display:flex;align-items:center;padding:5px 6px;background:#fff;border-bottom:1px solid #D6DEE8}
.pc-ga .pga-strip.pga-ra{justify-content:flex-end}
.pc-ga .pga-row{position:relative;flex:none;display:flex;align-items:center;gap:4px;transform-origin:left center}
.pc-ga .pga-ra .pga-row{transform-origin:right center}
.pc-ga .pga-rw{position:relative;display:inline-flex;flex:none;border-radius:8px}
.pc-ga .pga-rw::after{content:"";position:absolute;inset:-3px;border:2px solid transparent;border-radius:9px;transition:border-color .15s,background-color .15s}
.pc-ga .pga-rw.hit::after{border-color:#F59E0B}
.pc-ga .pga-rw.foc::after,.pc-ga .pga-rw.hot::after{border-color:#F59E0B}
.pc-ga .pga-view{position:relative;height:124px;overflow:hidden}
.pc-ga .pga-view.pga-crop{height:102px}
.pc-ga .pga-scene{left:0;top:0;width:200px;height:124px}
.pc-ga .pga-crop .pga-scene{top:-22px}
.pc-guide-hd{display:flex;align-items:center;gap:10px}
.pc-guide-map{position:relative;flex:none;width:72px;height:45px;border-radius:4px;background:#E9EEF5;border:1px solid #CBD5E1;overflow:hidden}
.pc-guide-map i{position:absolute;box-sizing:border-box;border:1px solid #B6C3D3;background:#fff;border-radius:1px}
.pc-guide-map i.pc-map-hit{border:1.5px solid #F59E0B;background:rgba(245,158,11,.25)}
.pc-guide-map b{position:absolute;width:8px;height:8px;margin:-4px 0 0 -4px;border-radius:50%;background:#F59E0B;box-shadow:0 0 0 2px #fff;animation:pc-map-dot 1.2s ease-in-out infinite}
@keyframes pc-map-dot{50%{transform:scale(1.5)}}
@media(prefers-reduced-motion:reduce){.pc-guide-map b{animation:none}}
""")

# ── 버전 문자열(BUILD_VERSION·하단 서명) ──
R("const BUILD_VERSION='PageCraft v12.57.0 · 사용법 움직이는 그림';", "const BUILD_VERSION='PageCraft v12.58.0 · 사용법 실제 단추 · 위치 지도';")
R('Jungmin Jo · PageCraft v12.57.0</span>', 'Jungmin Jo · PageCraft v12.58.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
