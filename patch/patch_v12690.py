"""PageCraft v12.69.0 — 사용법 안내: 굵게 실제 적용·회전 손잡이 아래·실제 예시 양식·마우스 동선 단축·엑셀 설명 위치·영상 재생 애니메이션
기준: v12.68.0 Lite.
 1) 글씨 장면 '굵게': 예시 글자 기본 600·굵게 900 → 둘 다 같은 굵은 글꼴(Pretendard 400·700만 내장)로 그려져 차이 없음
    → 기본 400·굵게 700 (실제 글꼴 두 굵기 그대로)
 2) 도형 장면 회전 손잡이: 그림은 위, 실제 앱은 아래(pcRotHandle 기본 pc-rot-below)
    → 그림도 아래 + 이음줄, 설명 '아래 동그란 손잡이', 끄는 방향·도형 자리 다시 계산
 3) '양식으로 페이지 추가' 장면: 가상 색 상자 → 카드 아래 실제 예시 양식(같은 그림 복제)
    고르기 창 3칸 = 아래 1~3번째, 고른 양식이 새 장·큰 화면에 그대로. 지금 장 = 페이지 목록 실제 썸네일
    아래 썸네일마다 분류 이름 표, 끝 줄 '그 밖의 분류: … · 외 N종'(할 일 3-7 양식 분류 설명)
 4) 마우스 동선: (a) 매번 오른쪽 아래 고정 자리에서 출발(그리기 직후 위치를 바꿔 왼쪽 위에서 날아오기까지 함)
    → 첫 목표 바로 옆에서 전환 없이 시작 (b) 거리와 상관없이 0.6초 → 거리 비례 0.2~0.52초(끌기 중은 도형과 같이 0.6초)
    (c) 글씨 장면은 글상자 고른 상태로 시작(글상자로 갔다 단추로 되돌아오는 길 없앰)
 5) 표와 그래프 단계: 엑셀 붙여넣기 설명 자리 안내 + [▶ 붙여넣기 방법 보기] = 그 설명 창을 안내 위에 바로 엶
 6) 영상 장면: 재생 막대만 → 영상 칸 안에서 해·구름·언덕·공이 움직이는 짧은 애니메이션(멈춤 화면은 흐린 첫 장면)
Usage: python3 -I patch/patch_v12690.py <PageCraft_v12.68.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.68.0 · Shift 크기 조절·화살표 끌어 그리기·흐름도 간편 색·간편바 효과'" in html, 'needs v12.68.0'
assert 'pc-v12690' not in html, 'already patched'

# ── CSS (pc-ui-css 사용법 그림 구역) ───────────────────────
# 실제 양식 그림(.pga-art) 안쪽은 장면 규칙(div 절대 위치)에서 뺌 — 특이도 그대로(:where)
R('.pc-ga div{position:absolute;box-sizing:border-box}',
  '.pc-ga div:where(:not(.pga-art *)){position:absolute;box-sizing:border-box}')
# 1) 굵게: 내장 글꼴 굵기(400·700) 그대로
R('.pc-ga .pga-tx{font-size:15px;line-height:24px;text-align:center;font-weight:600;',
  '.pc-ga .pga-tx{font-size:15px;line-height:24px;text-align:center;font-weight:400;')
R('.pc-ga .pga-tx.sel{border-color:#2563EB}.pc-ga .pga-tx.bold{font-weight:900}',
  '.pc-ga .pga-tx.sel{border-color:#2563EB}.pc-ga .pga-tx.bold{font-weight:700}')
# 2) 회전 손잡이 아래 + 이음줄(실제 #stageHost .pc-rot-handle.pc-rot-below 모양)
R('.pc-ga .pga-hd.hd2{left:50%;top:-16px;margin-left:-4px;border-radius:50%}',
  '.pc-ga .pga-hd.hd2{left:50%;bottom:-17px;margin-left:-4px;border-radius:50%}\n'
  '.pc-ga .pga-hd.hd2::after{content:"";position:absolute;left:50%;bottom:100%;width:1.5px;height:10px;margin-left:-.75px;background:#2563EB}')
R('.pc-ga .pga-sh.rot{transform:rotate(25deg)}', '.pc-ga .pga-sh.rot{transform:rotate(-30deg)}')
# 3) 실제 양식 그림 칸
R('.pc-ga .pga-pg,.pc-ga .pga-tl{',
  '.pc-ga .pga-art{inset:0;overflow:hidden;background:#fff;font:400 16px/normal Pretendard,"Malgun Gothic",sans-serif;letter-spacing:normal;color:#1d344b}\n'
  '.pc-ga .pga-art>.rv-stage{position:absolute;left:0;top:0;transform:scale(var(--s,.04));transform-origin:0 0;pointer-events:none}\n'
  '.pc-ga .pga-mv{z-index:2;background:#fff}\n'
  '.pc-ga .pga-pg,.pc-ga .pga-tl{')
# 6) 영상 칸 안 애니메이션
R('.pc-ga .pga-vid{border-radius:4px;background:#1E293B}',
  '.pc-ga .pga-vid{border-radius:4px;background:#1E293B;overflow:hidden}\n'
  '.pc-ga .pga-mov{background:linear-gradient(#38BDF8,#E0F2FE);opacity:.4;transition:opacity .35s}\n'
  '.pc-ga .pga-vid.play .pga-mov{opacity:1}\n'
  '.pc-ga .pga-sun{border-radius:50%;background:#FDE047;box-shadow:0 0 6px 2px rgba(253,224,71,.7)}\n'
  '.pc-ga .pga-cl{border-radius:4px;background:#fff}\n'
  '.pc-ga .pga-hill{border-radius:50% 50% 0 0/100% 100% 0 0;background:#4ADE80}\n'
  '.pc-ga .pga-hill.h2{background:#16A34A}\n'
  '.pc-ga .pga-ball{border-radius:50%;background:#EF4444;box-shadow:inset -2px -2px 0 rgba(0,0,0,.18)}\n'
  '.pc-ga .pga-vid.play .pga-sun{animation:pga-sun 2.4s linear forwards}\n'
  '.pc-ga .pga-vid.play .pga-cl{animation:pga-cl 2.4s linear forwards}\n'
  '.pc-ga .pga-vid.play .pga-hill{animation:pga-hl 2.4s linear forwards}\n'
  '.pc-ga .pga-vid.play .pga-hill.h2{animation-name:pga-h2}\n'
  '.pc-ga .pga-vid.play .pga-bx{animation:pga-bx 2.4s linear forwards}\n'
  '.pc-ga .pga-vid.play .pga-ball{animation:pga-bn .3s ease-out infinite alternate}\n'
  '.pc-ga.pga-rm .pga-vid.play *{animation:none}\n'
  '@keyframes pga-sun{to{transform:translate(58px,-3px)}}\n'
  '@keyframes pga-cl{to{transform:translateX(-30px)}}\n'
  '@keyframes pga-hl{to{transform:translateX(-14px)}}\n'
  '@keyframes pga-h2{to{transform:translateX(-34px)}}\n'
  '@keyframes pga-bx{to{transform:translateX(66px)}}\n'
  '@keyframes pga-bn{to{transform:translateY(-12px)}}')
R('transition:transform 1.8s linear}', 'transition:transform 2.4s linear}')
# 5) 안내에서 연 붙여넣기 방법 창은 안내 위로
R('.pc-paste-help[hidden]{display:none;',
  '.pc-paste-help.pc-ph-top{z-index:30010}\n.pc-paste-help[hidden]{display:none;')
# 3) 아래 썸네일: 분류 이름 표 · 끝 줄(그 밖의 분류 | 외 N종)
R('.rv-guide-card .pc-guide-tpl-more{grid-column:1/-1;text-align:right;font-size:11.5px;color:#64748B}',
  '.rv-guide-card .pc-guide-tpl-more{grid-column:1/-1;display:flex;justify-content:space-between;gap:10px;font-size:11.5px;color:#64748B;word-break:keep-all}\n'
  '.rv-guide-card .pc-guide-tpl-more b{flex:none;margin-left:auto;font-weight:600}\n'
  '.rv-guide-card .pc-guide-tpl-cat{position:absolute;left:4px;bottom:4px;padding:0 6px;border-radius:5px;background:rgba(15,39,64,.8);color:#fff;font-size:10.5px;font-weight:700;line-height:16px;white-space:nowrap}')

# ── 안내 글(GUIDE_STEPS) ─────────────────────────────────
R('<b>위 동그란 손잡이</b> = 돌리기', '<b>아래 동그란 손잡이</b> = 돌리기')
R("{target:'.ribbon [data-action=insertTable]',extra:['.ribbon [data-action=insertChart]'],ga:'table',title:'표와 그래프',body:'<b>표</b>·<b>그래프</b>를 넣고 클릭하면 오른쪽에 <b>칸·수치 설정</b>이 바로 열립니다.',ex:'엑셀에서 복사 → 표·그래프 선택 → Ctrl+V 로 바로 붙여넣기'}",
  "{target:'.ribbon [data-action=insertTable]',extra:['.ribbon [data-action=insertChart]'],demo:'paste',tryLabel:'붙여넣기 방법 보기',ga:'table',title:'표와 그래프',body:'<b>표</b>·<b>그래프</b>를 넣고 클릭하면 오른쪽에 <b>칸·수치 설정</b>이 바로 열립니다.<br>엑셀 붙여넣는 방법은 그래프를 고르면 뜨는 간편편집바 <b>📋&nbsp;붙여넣기&nbsp;방법</b>에 있습니다.',ex:'엑셀에서 복사 → 표·그래프 선택 → Ctrl+V 로 바로 붙여넣기'}")

# ── 장면(PC_GA) ─────────────────────────────────────────
# 3) 양식: 고르기 창 3칸·새 장·큰 화면 = 아래 실제 예시(art), 없으면 색 상자 그대로
R("""  +gaD('pga-pl',6,28,30,90,gaD('pga-pg c1',0,0,30,21,gaD('pga-band',0,0,30,6))+gaD('pga-pg c3',0,25,30,21,gaD('pga-band',0,0,30,6))+gaD('pga-pg pga-op c2 pga-new',0,50,30,21,gaD('pga-band',0,0,30,6)))
  +gaD('pga-sl c1',42,28,152,90,gaD('pga-band',0,0,152,22)+gaLn(12,34,90)+gaLn(12,46,120)+gaLn(12,58,70))
  +gaD('pga-pop',42,25,152,62,'<span class="pga-cap">양식 고르기</span>'+gaD('pga-tl c1 t1',8,22,40,30,gaD('pga-band',0,0,40,9))+gaD('pga-tl c2 t2',56,22,40,30,gaD('pga-band',0,0,40,9))+gaD('pga-tl c3 t3',104,22,40,30,gaD('pga-band',0,0,40,9))),
  s:[['m','.pga-r1,.k1'],['c'],['+','.pga-pop'],['m','.t2'],['c'],['+','.t2','sel',380],['-','.pga-pop'],['+','.pga-new'],['-','.pga-sl','c1',0],['+','.pga-sl','c2',700]]},""",
  """  +gaD('pga-pl',6,28,30,90,gaD('pga-pg c1 pga-cp',0,0,30,21,gaD('pga-band',0,0,30,6))+gaD('pga-pg pga-op c2 pga-new',0,25,30,21,gaD('pga-band',0,0,30,6)))
  +gaD('pga-sl c1 pga-main',50,28,128,90,gaD('pga-band',0,0,128,22)+gaLn(12,34,80)+gaLn(12,46,100)+gaLn(12,58,60)+gaD('pga-op pga-mv c2',0,0,128,90,gaD('pga-band',0,0,128,22)+gaLn(12,34,70)+gaLn(12,46,96)))
  +gaD('pga-pop',40,25,156,64,'<span class="pga-cap">양식 고르기</span>'+gaD('pga-tl c1 t1',8,22,44,31,gaD('pga-band',0,0,44,9))+gaD('pga-tl c2 t2',56,22,44,31,gaD('pga-band',0,0,44,9))+gaD('pga-tl c3 t3',104,22,44,31,gaD('pga-band',0,0,44,9))),
  art:(v,A)=>{const T=A.tpl,g=s=>v.querySelector(s); /*pc-v12690 아래 예시 양식 1~3 = 고르기 창, 2번째를 골라 새 장*/
   if(T.length>=3){['.t1','.t2','.t3'].forEach((s,i)=>gaArt(g(s),T[i]));gaArt(g('.pga-new'),T[1]);gaArt(g('.pga-mv'),T[1]);}
   if(A.cur){gaArt(g('.pga-cp'),A.cur);gaArt(g('.pga-main'),A.cur);}},
  s:[['m','.pga-r1,.k1'],['c'],['+','.pga-pop'],['m','.t2'],['c'],['+','.t2','sel',380],['-','.pga-pop'],['+','.pga-new'],['+','.pga-mv','on',900]]},""")
# 4c) 글씨: 글상자 고른 상태로 시작
R("""h:gaD('pga-sl',8,8,184,108,gaD('pga-tx',36,54,112,26,'안녕하세요')
  +gaD('pga-pop pga-qb pga-fb',8,6,150,22,""",
  """h:gaD('pga-sl',8,8,184,108,gaD('pga-tx sel',36,54,112,26,'안녕하세요')
  +gaD('pga-pop pga-qb pga-fb on',8,6,150,22,""")
R("""  s:[['m','.pga-tx'],['c'],['+','.pga-tx','sel',0],['+','.pga-qb'],['m','.pga-r0,.q-b'],""",
  """  s:[['m','.pga-r0,.q-b'],""")
# 2) 도형: 회전 손잡이 아래 → 도형을 위쪽으로 옮겨 손잡이가 장 안에, 끄는 끝점(a1~a3) 다시 계산
R("""gaD('pga-sh pga-op sel',24,30,50,30,'<div class="pga-hd hd1"></div><div class="pga-hd hd2"></div>')+gaD('pga-a a1',109,53,0,0)+gaD('pga-a a2',158,80,0,0)+gaD('pga-a a3',134,31,0,0)),""",
  """gaD('pga-sh pga-op sel',24,22,50,30,'<div class="pga-hd hd1"></div><div class="pga-hd hd2"></div>')+gaD('pga-a a1',109,38,0,0)+gaD('pga-a a2',158,61,0,0)+gaD('pga-a a3',137,68,0,0)),""")
R("""['s','.pga-sh','left:84px;top:38px'],['m','.a1',700],['u'],['m','.hd1'],['d'],['s','.pga-sh','width:74px;height:42px'],""",
  """['s','.pga-sh','left:84px;top:20px'],['m','.a1',700],['u'],['m','.hd1'],['d'],['s','.pga-sh','width:74px;height:40px'],""")
# 6) 영상: 칸 안 움직이는 그림
R("""gaD('pga-op pga-vid',30,10,110,64,gaD('pga-play',43,20,24,24,'▶')+gaD('pga-prog',8,54,94,4,gaD('pga-fill',0,0,94,4)))),
  s:[['m','.pga-r0,.k1'],['c'],['+','.pga-vid'],['m','.pga-r1,.k2'],['c'],['+','.pga-vid','play',2100]]},""",
  """gaD('pga-op pga-vid',30,10,110,64,gaD('pga-mov',0,0,110,64,gaD('pga-sun',12,8,13,13)+gaD('pga-cl',58,9,24,8)+gaD('pga-cl',88,17,16,6)+gaD('pga-hill',-10,34,150,40)+gaD('pga-hill h2',-30,44,200,30)+gaD('pga-bx',10,38,0,0,gaD('pga-ball',0,0,8,8)))
   +gaD('pga-play',43,20,24,24,'▶')+gaD('pga-prog',8,54,94,4,gaD('pga-fill',0,0,94,4)))),
  s:[['m','.pga-r0,.k1'],['c'],['+','.pga-vid'],['m','.pga-r1,.k2'],['c'],['+','.pga-vid','play',2600]]},""")

# ── 그림 엔진(pcGA) ─────────────────────────────────────
# 3) 실제 양식 그림 복제(아이디·data-action 등 지워 찾기·단축키와 안 섞임)
R("const PC_GA_CUR=",
  "function gaArt(el,stage){if(!el||!stage)return;const w=document.createElement('div'),c=stage.cloneNode(true);w.className='pga-art';c.classList.remove('thumb-stage');c.style.transform=''; /*pc-v12690*/\n"
  " const A=['id','data-action','data-object-id','tabindex','contenteditable'];for(const e of [c,...c.querySelectorAll('[id],[data-action],[data-object-id],[tabindex],[contenteditable]')])A.forEach(a=>e.removeAttribute(a));\n"
  " w.append(c);el.append(w);w.style.setProperty('--s',(w.clientWidth/1120).toFixed(4));}\n"
  "const PC_GA_CUR=")
# 4a·4b) 마우스: 첫 목표 옆에서 시작(전환 없이), 이동 시간 = 거리 비례(끌기 중은 0.6초 = 도형 움직임과 같이)
R("const put=(x,y)=>{const c=q('.pga-cur');",
  "let cx=0,cy=0,art=null;\n"
  " const at=el=>{const b=box.getBoundingClientRect(),r=el.getBoundingClientRect(),k=box.offsetWidth/(b.width||1);return [(r.left-b.left+r.width/2)*k,(r.top-b.top+r.height*.6)*k];};\n"
  " const put=(x,y)=>{cx=x;cy=y;const c=q('.pga-cur');")
R("const to=el=>{const b=box.getBoundingClientRect(),r=el.getBoundingClientRect(),k=box.offsetWidth/(b.width||1);put((r.left-b.left+r.width/2)*k,(r.top-b.top+r.height*.6)*k);};",
  "const to=el=>{const [x,y]=at(el),c=q('.pga-cur'),ms=c?.classList.contains('dn')?600:Math.round(Math.min(520,Math.max(200,150+Math.hypot(x-cx,y-cy)*2.6)));if(c)c.style.transitionDuration=ms+'ms';put(x,y);return ms;}; /*pc-v12690 거리 비례*/")
R("if(strip)v.querySelectorAll('.pga-fb').forEach(e=>e.remove());box.append(v);box.insertAdjacentHTML('beforeend',PC_GA_CUR);put(168,box.offsetHeight-20);};",
  "if(strip)v.querySelectorAll('.pga-fb').forEach(e=>e.remove());box.append(v);if(sc.art&&art)try{sc.art(v,art);}catch(e){}\n"
  "  const f=sc.s.find(x=>x[0]==='m'),fe=f&&q(f[1]);let [x,y]=fe?at(fe):[168,box.offsetHeight-20];if(fe){x=Math.min(x+14,box.offsetWidth-12);y=Math.min(y+16,box.offsetHeight-12);} /*pc-v12690 첫 목표 바로 옆에서 시작*/\n"
  "  box.insertAdjacentHTML('beforeend',PC_GA_CUR.replace('<i ',`<i style=\"transform:translate(${Math.round(x)}px,${Math.round(y)}px)\" `));cx=x;cy=y;};")
R("if(op==='m'){if(rm)continue;if(el){last=el;to(el);}await wait(b??650);}",
  "if(op==='m'){if(rm)continue;if(el){last=el;const ms=to(el);await wait(b??ms+60);}else await wait(b??300);}")
R("const go=()=>{if(!alive())return;try{strip=gaReal(sc,box);}catch(e){strip=null;}",
  "const go=()=>{if(!alive())return;try{strip=gaReal(sc,box);}catch(e){strip=null;}\n"
  "  if(sc.art)art={tpl:[...document.querySelectorAll('.rv-guide-card .pc-guide-tpl-art>.rv-stage')],cur:document.querySelector('.page-row.active .thumb-stage')};")

# 동작 줄이기: 끝 장면을 그린 뒤 남은 전환을 바로 끝냄(크기 재기로 화면이 먼저 그려져 0.3초 흐려짐이 남던 것)
R("if(rm){box.classList.add('pga-rm');play();return;}",
  "if(rm){box.classList.add('pga-rm');play().then(()=>{for(const a of box.getAnimations({subtree:true}))try{a.finish();}catch(e){}});return;} /*pc-v12690*/")

# ── 3) 아래 썸네일: 분류 이름 · 그 밖의 분류 ───────────────
R("a.title=t.name;const pg=M.createPage(t,PALETTES.find(q=>q.id===t.recommendedThemeId)||base,0);applyRecommendedFonts(pg);a.append(V.renderPage(pg,CATALOG,PALETTES,'thumb'));box.append(a);}",
  "a.title=t.name;const pg=M.createPage(t,PALETTES.find(q=>q.id===t.recommendedThemeId)||base,0);applyRecommendedFonts(pg);a.append(V.renderPage(pg,CATALOG,PALETTES,'thumb'));\n"
  "   const c=document.createElement('span');c.className='pc-guide-tpl-cat';c.textContent=t.category.split(' · ')[0];a.append(c);box.append(a);} /*pc-v12690 분류 이름*/")
R("const more=pcTplCount()-pick.length;if(more>0){const m=document.createElement('div');m.className='pc-guide-tpl-more';m.textContent='외 '+more+'종';box.append(m);}",
  "const more=pcTplCount()-pick.length;if(more>0){const m=document.createElement('div');m.className='pc-guide-tpl-more';\n"
  "   const rest=[...new Set(CATALOG.map(t=>t.category))].filter(c=>c!=='기존 테마 예시 · 6종'&&c!=='기본'&&!seen.has(c)).map(c=>c.split(' · ')[0]);\n"
  "   m.innerHTML=(rest.length?'<span>그 밖의 분류: '+rest.join(' · ')+'</span>':'')+'<b>외 '+more+'종</b>';box.append(m);}")

# ── 5) [▶ 붙여넣기 방법 보기] ─────────────────────────────
R("else if(s.demo==='find'){const i=$('#pcFindInput')",
  "else if(s.demo==='paste'){setTimeout(()=>{if(!guideOpen()||!PC_GD)return;pcPasteHelp(btn);const p=$('#pcPasteHelp');if(p&&!p.hidden){p.classList.add('pc-ph-top');PC_GD.paste=1;\n"
  "   const c=btn.closest('.rv-guide-card')?.getBoundingClientRect();if(c){p.style.left=Math.max(8,Math.min(innerWidth-p.offsetWidth-8,c.left))+'px';p.style.top=Math.max(8,c.top-p.offsetHeight-10)+'px';}}});} // 안내 카드 바로 위(카드 글 안 가림) /*pc-v12690 엑셀 붙여넣기 방법 창(누른 클릭이 문서 메뉴 닫기까지 끝난 뒤 엶)*/\n"
  " else if(s.demo==='find'){const i=$('#pcFindInput')")
R("if(d.find){const i=$('#pcFindInput')",
  "if(d.paste){const p=$('#pcPasteHelp');if(p){p.hidden=true;p.classList.remove('pc-ph-top');}}\n if(d.find){const i=$('#pcFindInput')")

R("const ph=$('#pcPasteHelp');if(ph&&!o)ph.hidden=true;return;}",
  "const ph=$('#pcPasteHelp');if(ph&&!o&&!ph.classList.contains('pc-ph-top'))ph.hidden=true;return;} /*pc-v12690 안내에서 연 창은 간편바 다시 그려도 그대로*/")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.68.0 · Shift 크기 조절·화살표 끌어 그리기·흐름도 간편 색·간편바 효과';", "const BUILD_VERSION='PageCraft v12.69.0 · 사용법 안내: 굵게·회전 손잡이·실제 예시 양식·마우스 동선·엑셀 설명 자리·영상 애니메이션';")
R('Jungmin Jo · PageCraft v12.68.0</span>', 'Jungmin Jo · PageCraft v12.69.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
