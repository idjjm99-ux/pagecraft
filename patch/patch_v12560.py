"""PageCraft v12.56.0 — 한 기능 한 자리
기준: v12.55.0 Lite.
 1) 위 서식 줄(글꼴~배경 투명도 18칸) 없앰 — 같은 기능은 간편편집바·상세 설정 한 곳에
    · 개체 글꼴 → 간편편집바 ⋯ 더보기 (같은 #fontFamily 칸을 옮겨 씀: 내 글꼴·묶음 그대로)
    · 배경 투명도 → 상세 설정 › 콘텐츠 및 꾸밈 '배경색' 바로 아래
    · 페이지 배경색 → 위 도구줄 테마 칸 옆 · 좌우 교환 단추는 상세 설정 › 페이지 설정에만
 2) 간편편집바 한 줄: 자동·흰·검정 글씨, 글머리·번호도 ⋯ 더보기로. 여러 글상자 한꺼번에 글자 맞춤 → 여러 개 바 ⋯ 안
 3) 잠금 안내: 클릭만으로는 안 뜸. 잠긴 개체를 끌 때만 [이것만 풀기][이 페이지 모두 풀기] + 자물쇠 깜빡임(말풍선 '여기서 풀기'는 뺌)
 4) 설정 찾기: 빠진 기능 전부 연결(개체 글꼴·글자 서식·글씨색·그라데이션·기호·테두리 두께·배경 투명도),
    '풀기'로 이 페이지 모두 풀기 / 문서 전체 풀기 / 이 개체만 풀기
 5) 버그: 양식 글상자(처음부터 잠김)에서 글자 크기를 올려도 '상자에 맞춰 줄이기'가 되돌려 조금만 커짐
    → 크기를 직접 바꾸면 상자를 새 크기에 맞게 늘림(왼쪽 위 자리 그대로, 오른쪽·아래로. 페이지 밖으론 안 나감)
 6) 사용법 안내 14단계 유지: 글씨·배경색·좌우 교환·배치 잠금 설명을 새 자리로, 그라데이션 단계 → 설정 찾기
Usage: python3 -I patch/patch_v12560.py <PageCraft_v12.55.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.55.0 · 단추 겹침 정리'" in html, 'needs v12.55.0'
assert 'pc-v12560' not in html, 'already patched'

# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12560*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# ── 1) 위 서식 줄 없앰 ──
a = html.index('<div class="ribbon-group ribbon-format">')
b = html.index('<div class="ribbon-group"><select id="themeSelect"', a)
seg = html[a:b]
assert seg.endswith('</label></div>\n'), seg[-40:]
fi = seg.index('<select data-target="text" id="fontFamily"'); fontsel = seg[fi:seg.index('</select>', fi) + 9]
pi = seg.index('<label class="rv-color-scope rv-page-scope"'); pagebg = seg[pi:seg.index('</label>', pi) + 8]
html = html[:a] + html[b:]
R('<option value="document">문서 전체</option></select><button class="tool-btn" data-action="swapLayout" title="현재 페이지의 모든 배치 개체 좌우 교환 · 잠금 상태 유지">⇄ <small>좌우 교환</small></button>',
  '<option value="document">문서 전체</option></select>' + pagebg)
R('</div>\n<main class="workspace">', '</div>\n<div id="pcPark" hidden>' + fontsel + '</div>\n<main class="workspace">')
# 위 줄 값 맞추기: 글꼴 칸만 남음(투명도는 상세 설정에서 직접 그림)
R("""if(o){$('#fontFamily').value=o.style.fontFamily||'Malgun Gothic';$('#fontSize').value=o.style.fontSize;$('#textColor').value=M.isHex(o.style.textColor)?o.style.textColor:'#1D314B';$('#fillColor').value=M.isHex(visibleBackgroundObject(o).style.fill)?visibleBackgroundObject(o).style.fill:'#E7EFF7';const stroke=$('#rvObjectStrokeColor');if(stroke)stroke.value=M.isHex(o.style.stroke)?o.style.stroke:'#687F95';}$('#bgTransparency').value=o?.style?.bgTransparency||0;$('#bgTransparency').disabled=!o||!['text','shape'].includes(o.kind);$('#bgTransparencyValue').textContent=($('#bgTransparency').value||0)+'%';""",
  """if(o){const ff=$('#fontFamily');if(ff)ff.value=o.style.fontFamily||'Malgun Gothic';}""")
# 배경 투명도: 상세 설정 배경색 바로 아래
R("""+row('배경색','fill',M.isHex(visibleBackgroundObject(o,p).style.fill)?visibleBackgroundObject(o,p).style.fill:'#FFFFFF','color')+""",
  """+row('배경색','fill',M.isHex(visibleBackgroundObject(o,p).style.fill)?visibleBackgroundObject(o,p).style.fill:'#FFFFFF','color')+(['text','shape'].includes(o.kind)?`<label class="prop-row pc-opacity-row" title="개체 배경만 투명하게 (글자는 그대로)"><span>배경 투명도 <output id="bgTransparencyValue">${Number(o.style.bgTransparency)||0}%</output></span><input id="bgTransparency" type="range" min="0" max="100" step="5" value="${Number(o.style.bgTransparency)||0}" aria-label="개체 배경 투명도"></label>`:'')/*pc-v12560*/+""")

# ── 2) 간편편집바 한 줄 ──
R("function updateQuickBar(){\n const restoreTool=", "function updateQuickBar(){pcPark();\n const restoreTool=")
R("single:['[data-action=symbols]',", "single:['.quick-colors .text-swatch','[data-rich=insertUnorderedList]','[data-rich=insertOrderedList]','[data-action=symbols]',")

# ── 3) 잠금 안내는 끌 때만 ──
R("var PC_LOCK_LAST=[];", "var PC_LOCK_LAST=[],pcLockPend=null;/*pc-v12560 잠금 안내는 끌 때만*/")
R("status(pcLockWhy(active,children,objects,handle?null:stagePoint(e)));pcLockOffer();e.preventDefault();return;",
  "pcLockPend={why:pcLockWhy(active,children,objects,handle?null:stagePoint(e)),ids:[...PC_LOCK_LAST],x:e.clientX,y:e.clientY};e.preventDefault();return;")
seg, at = cut("let pcLockTry=null;", "document.addEventListener('pointerup',()=>{pcLockTry=null;},true);")
assert 'pcLockAttention' in seg
html = html[:at] + """document.addEventListener('pointermove',e=>{const t=pcLockPend;if(!t||!(e.buttons&1))return; /*pc-v12560 잠긴 개체를 6px 넘게 끌면 그때 까닭·풀기 단추*/
 if(Math.hypot(e.clientX-t.x,e.clientY-t.y)>6){pcLockPend=null;PC_LOCK_LAST=t.ids;status(t.why);pcLockOffer();}},true);
document.addEventListener('pointerup',()=>{pcLockPend=null;},true);""" + html[at:]
assert html.count('pcLockAttention') == 0

# ── 4) 설정 찾기 ──
R(" ['개체 글꼴·글자 크기·색','위쪽 도구줄','글꼴 폰트 글자 크기 굵게 밑줄 글씨색 색','','','@ribbonfont'],",
  """ ['개체 글꼴','간편편집바 › ⋯ 더보기','글꼴 폰트 서체 글씨체','object','','@qb:#fontFamily'],
 ['글자 크기·굵게·밑줄·맞춤','간편편집바','글자 크기 굵게 밑줄 맞춤 정렬 가운데 왼쪽 오른쪽','object','','@qb:[data-quick-font-size]'],
 ['글씨색 (자동·흰색·검정)','간편편집바','글씨색 글자색 글자 색 자동 흰색 검정','object','','@qb:input[data-quick-color]'],
 ['그라데이션','간편편집바 › ⋯ 더보기','그라데이션 두 색 이어지는 색','object','','@qb:[data-action=unifiedGradient]'],
 ['기호·특수문자','간편편집바 › ⋯ 더보기','기호 특수문자 화살표 별표 체크','object','','@qb:[data-action=symbols]'],
 ['테두리·선 두께','간편편집바 › ⋯ 더보기','테두리 두께 선 두께 굵기','object','','@qb:.rv-quick-stroke'],
 ['배경 투명도','선택 개체 › 콘텐츠 및 꾸밈','투명 투명도 반투명 불투명 배경','object','content','$#bgTransparency'],""")
R(" ['그룹 묶기·풀기',", """ ['이 페이지 잠금 모두 풀기','위 도구줄 › 배치 잠금','풀기 잠금 풀기 해제 전체 풀기 잠금 해제 모두','','','@lock:page:0'],
 ['문서 전체 잠금 풀기','위 도구줄 › 배치 잠금','풀기 잠금 풀기 해제 전체 풀기 문서 모든 페이지','','','@lock:doc:0'],
 ['이 개체만 잠금 풀기','간편편집바 › 자물쇠','풀기 잠금 풀기 해제 개체 하나','object','','@qb:[data-action=locked]'],
 ['그룹 묶기·풀기',""")
R("return PC_FIND.filter((_,i)=>[0,2,13,7,14,16].includes(i));",
  "return PC_FIND.filter(r=>['그래프 수치(데이터)','개체 배경색','페이지 배경색','개체 잠금','페이지·문서 전체 글꼴','개체 글꼴'].includes(r[0]));")
R(" if(target==='@ribbonfont'){pcFlash($('#fontFamily')?.closest('.ribbon-group')||$('#fontFamily'));status('글꼴·글자 크기·색은 위쪽 도구줄에서 바꿉니다(개체를 먼저 선택).');return;}",
  " if(target&&target.startsWith('@lock:')){const b=$('.ribbon [data-action=pageLockMenu]');if(b){pcLockOpen(b);const k=$(`#pcLockPop [data-pc-lock=\"${target.slice(6)}\"]`);if(k){k.focus({preventScroll:true});pcFlash(k,{scroll:false});}}return;}")
R(" if(target==='@chartdata'&&!chartDataHint()){status('그래프를 먼저 선택하세요.');return;}",
  " if(target&&target.startsWith('@qb:')){pcQbGo(name,target.slice(4));return;}\n if(target==='@chartdata'&&!chartDataHint()){status('그래프를 먼저 선택하세요.');return;}")
R("EXT.on('afterQuickBar',pcLockBadge);EXT.on('afterRibbon',pcLockBadge);",
  """EXT.on('afterQuickBar',pcLockBadge);EXT.on('afterRibbon',pcLockBadge);
/* pc-v12560 한 기능 한 자리: 개체 글꼴 칸(#fontFamily 하나)을 간편편집바 ⋯ 더보기로 옮겨 씀. 바를 다시 그리기 전에 보관함(#pcPark)으로 돌려놓음 */
function pcPark(){const f=document.getElementById('fontFamily'),k=document.getElementById('pcPark');if(f&&k&&f.parentElement!==k){const w=f.closest('.pc-qb-font');k.append(f);w?.remove();}}
EXT.on('afterQuickBar',()=>{const bar=$('#quickBar'),f=document.getElementById('fontFamily');const o=selected().length===1?obj():null;
 if(!bar||bar.hidden||!f||!o||!['text','shape'].includes(o.kind)||bar.classList.contains('rv-quick-flow'))return;const pay=bar.querySelector('.quick-payload');if(!pay)return;
 const w=document.createElement('label');w.className='pc-qb-font rv-qb-extra';w.title='개체 글꼴';const c=document.createElement('small');c.textContent='글꼴';w.append(f,c);
 const at=pay.querySelector('.quick-size-wrap');at?at.after(w):pay.prepend(w);f.disabled=false;f.value=o.style.fontFamily||'Malgun Gothic';
 const m=bar.querySelector('.rv-qb-more');if(m&&!st.qbMore)m.title='숨긴 도구 '+pay.querySelectorAll('.rv-qb-extra').length+'개 더 보기';});
EXT.on('afterQuickBar',()=>{const bar=$('#quickBar');if(!bar||bar.hidden||!bar.classList.contains('rv-multi-quickbar'))return; /*여러 글상자 한꺼번에 글자 맞춤(예전 위 서식 줄) → 여러 개 바 ⋯ 안*/
 const all=selected();if(all.length<2||!all.every(o=>['text','shape'].includes(o.kind)))return;const pay=bar.querySelector('.quick-payload'),m=bar.querySelector('.rv-qb-more');if(!pay)return;
 const ic={Left:'M4 6h16M4 10h10M4 14h16M4 18h10',Center:'M4 6h16M7 10h10M4 14h16M7 18h10',Right:'M4 6h16M10 10h10M4 14h16M10 18h10'},nm={Left:'왼쪽',Center:'가운데',Right:'오른쪽'},key={Left:'L',Center:'E',Right:'R'};
 const g=document.createElement('span');g.className='pc-qalign-group pc-multi-talign rv-qb-extra';g.setAttribute('role','group');g.setAttribute('aria-label','글자 맞춤');
 g.innerHTML=Object.keys(ic).map(k=>`<button class="pc-qalign" data-action="textAlign${k}" type="button" title="글자 ${nm[k]} 맞춤 (Ctrl+${key[k]})" aria-label="글자 ${nm[k]} 맞춤"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="${ic[k]}" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button>`).join('');
 m?pay.insertBefore(g,m):pay.append(g);if(m&&!st.qbMore)m.title='숨긴 도구 '+pay.querySelectorAll('.rv-qb-extra').length+'개 더 보기';});
function pcQbGo(name,sel){let bar=$('#quickBar');if(!bar||bar.hidden){status(`'${name}'은(는) 개체를 고르면 뜨는 간편편집바에 있습니다.`);pcFlash($('#stageViewport'),{scroll:false});return;}
 if(st.quickCollapsed)bar.querySelector('[data-action=quickFold]')?.click();
 let el=bar.querySelector(sel);if(!el){status(`'${name}'은(는) 이 개체에는 없습니다. 글상자·도형을 고르세요.`);return;}
 if(el.closest('.rv-qb-extra')&&!st.qbMore){st.qbMore=true;pxStore.set('pc-qb-more','1');updateQuickBar();el=bar.querySelector(sel);if(!el)return;}
 pcFlash(el.closest('label')||el,{scroll:false});if(el.matches('select,input[type=number]'))el.focus({preventScroll:true});}""")

# 저장본: 바를 비우기 전에 글꼴 칸을 보관함으로(안 그러면 글상자 고른 채 저장 시 저장본에서 글꼴 칸이 사라짐)
R("  for(const id of ['stageHost','pageList','inspector','quickBar',",
  "  {const f=doc.querySelector('#quickBar #fontFamily'),k=doc.querySelector('#pcPark');if(f&&k){k.append(f);f.disabled=false;}}/*pc-v12560*/\n  for(const id of ['stageHost','pageList','inspector','quickBar',")

# ── 5) 글자 크기 직접 바꾸면 양식 글상자도 그 크기로(자동 줄이기가 되돌리지 않게 상자를 늘림) ──
R("""else {o.style[key==='color'?'textColor':key]=value;if(key==='color')o.style.userTextColorOverride=value!=='auto';""",
  """else {o.style[key==='color'?'textColor':key]=value;if(grow)Object.assign(o,grow);if(key==='color')o.style.userTextColorOverride=value!=='auto';""")
R(""" mutate(()=>{if(key==='bold')o.style.fontWeight=o.style.fontWeight>=700?400:700;""",
  """ const grow=key==='fontSize'?pcFontGrow(o,M.clamp(Number(value),10,128)):null;
 mutate(()=>{if(key==='bold')o.style.fontWeight=o.style.fontWeight>=700?400:700;""")
R("function pcPark(){", """function pcFontGrow(o,fs){ /*pc-v12560 양식 글상자는 상자에 맞춰 글자를 줄여 그림(fitSampleText) → 직접 고른 크기가 들어가게 상자를 늘림*/
 if(o.kind!=='text'||o.role!=='template-text'||o.style.fontManual||o.textHtml)return null;
 const c=$(`#stageHost .rv-object[data-object-id="${CSS.escape(o.id)}"] .rv-text-content`);if(!c||!c.clientWidth)return null;
 const padW=o.w-c.clientWidth,padH=o.h-c.clientHeight,k=c.cloneNode(true);k.removeAttribute('id');
 Object.assign(k.style,{position:'absolute',visibility:'hidden',left:'0',top:'0',height:'auto',maxHeight:'none',minHeight:'0',fontSize:fs+'px',whiteSpace:'pre',width:'max-content'});c.parentElement.append(k);
 const maxW=Math.max(o.w,M.W-o.x-20),w=Math.round(M.clamp(Math.ceil(k.scrollWidth)+padW+2,o.w,maxW));
 Object.assign(k.style,{whiteSpace:'',width:(w-padW)+'px'});const h=Math.round(M.clamp(Math.ceil(k.scrollHeight)+padH+2,o.h,Math.max(o.h,M.H-o.y)));k.remove();
 return w===o.w&&h===o.h?null:{w,h};}
function pcPark(){""")

# ── CSS: 위 서식 줄 글꼴 칸 규칙(이제 없음) 자리 → 간편편집바 ⋯ 글꼴 칸(줄 간격 칸과 같은 모양) ──
R("""#app .ribbon .ribbon-format select#fontFamily{width:172px}
@media(max-width:1499px){#app .ribbon .ribbon-format select#fontFamily{width:164px}#app .ribbon .rv-stroke-width select{max-width:68px}#app .ribbon .opacity-control{width:100px;min-width:100px}}
#app .ribbon .ribbon-format input#fontSize{width:54px}
@media(min-width:1351px) and (max-width:1398px){#app .ribbon .ribbon-format select#fontFamily{width:156px}#app .ribbon .ribbon-format input#fontSize{width:44px}#app .ribbon .opacity-control{width:80px;min-width:80px}}/* v12.51 1366 등: 도구줄 둘째 줄 여유 21px → 글자 크기·투명도 칸을 줄여 글꼴 이름 자리, 줄 수 그대로 */""",
"""#quickBar .pc-qb-font{display:inline-flex;flex-direction:column;align-items:center;gap:2px;font-size:10px}/* v12.56 개체 글꼴: 간편편집바 ⋯ 안 */
#quickBar .pc-qb-font select{width:146px;height:26px;border:1px solid #CBD5E1;border-radius:6px;font-size:11px;padding:0 2px}""")

# ── 6) 사용법 안내 ──
R("""{target:'#fontFamily',extra:['.ribbon [data-action=bold]','.ribbon [data-action=underline]',()=>gLabel('A')||gLabel('글씨색')],title:'글씨',body:'글자를 <b>두 번 클릭</b>해 고칩니다.<br>이 줄에서 <b>글꼴·굵게·밑줄·글씨색</b>을 바꿉니다.',ex:'글자 맞춤 Ctrl+L·E·R · 내 글꼴: 페이지 설정 › ＋ 내 글꼴'},""",
  """{target:'#quickBar .quick-payload',extra:['#quickBar [data-quick-move]'],demo:'text',tryLabel:'⋯ 더보기 눌러 보기',title:'글씨',body:'개체를 고르면 바로 위에 <b>간편편집바</b>가 뜹니다. 지금 글상자 하나를 골라 두었어요.<br>크기·굵게·밑줄·맞춤·글씨색·배경·잠금은 바로, 글꼴·그라데이션·기호는 <b>⋯ 더보기</b> 안.',ex:'글 고치기 = 두 번 클릭 · 글자 맞춤 Ctrl+L·E·R'},""")
R("""{target:'#rvGradientButton',title:'그라데이션',body:'두 색이 자연스럽게 이어지는 색을 칠합니다.<br>개체나 페이지를 고른 뒤 누르세요.',ex:'예) 제목 띠: 남색 → 보라'},""",
  """{target:'#pcFind',extra:['#pcFindList'],demo:'find',tryLabel:"'투명' 쳐 보기",title:'설정 찾기',body:'기능 이름을 치면 <b>그 자리로 바로</b> 데려갑니다.<br>어디 있는지 모를 때 먼저 여기서 찾으세요.',ex:'예) 투명 · 글꼴 · 그라데이션 · 풀기'},""")
R("""{target:()=>gLabel('페이지 배경'),extra:[()=>gLabel('개체 배경')],title:'배경색',body:'<b>페이지 배경</b>은 바탕 전체, <b>개체 배경</b>은 고른 도형 안쪽 색입니다.',ex:'예) 강조할 상자만 연한 노랑'},""",
  """{target:()=>gLabel('페이지 배경'),title:'배경색',body:'<b>페이지 배경</b>은 여기서 바탕 전체를 칠합니다.<br>도형 안쪽 색은 개체를 고르면 뜨는 간편편집바 <b>개체 배경</b>.',ex:'예) 강조할 상자만 연한 노랑 · 배경 투명도는 상세 설정'},""")
R("""{target:'.ribbon [data-action=swapLayout]',title:'좌우 교환',body:'그림과 글의 자리를 <b>좌우로 맞바꿉니다.</b>',ex:'예) 왼쪽 사진 → 오른쪽으로'},""",
  """{target:'#inspectorTabs [data-inspector-tab=page]',title:'좌우 교환',body:'<b>페이지 설정</b> 탭에서 그림과 글의 자리를 <b>좌우로 맞바꿉니다.</b>',ex:'예) 왼쪽 사진 → 오른쪽으로'},""")
R("""<br>막히면 <b>까닭</b>과 <b>풀기 단추</b>가 알림으로 뜹니다.',""", """<br>잠긴 개체를 <b>끌면</b> 그때 <b>풀기 단추</b>가 알림으로 뜹니다.',""")
R("""{target:'.ribbon [data-action=pageLockMenu]',title:'배치 잠금',body:'잠그면 실수로 끌어도 <b>움직이지 않습니다.</b><br>누르면 <b>모두 풀기 · 모두 잠그기</b> · 숫자 = 잠긴 개수<br>잠긴 개체를 <b>끌면</b> 그때 <b>풀기 단추</b>가 알림으로 뜹니다.',""",
  """{target:'#quickBar [data-action=locked]',demo:'lock',tryLabel:'한꺼번에 풀기 창',title:'배치 잠금',body:'잠긴 개체를 골라 두었어요. <b>빨간 자물쇠</b> = 잠김, 누르면 이것만 풀림.<br>잠긴 개체를 <b>끌면</b> 그때 <b>풀기 단추</b>가 알림으로 뜹니다.<br>한꺼번에는 위 <b>배치 잠금</b>(숫자 = 잠긴 개수).',""")
# 실제 동작으로 보여 주기: 단계에 들어가면 화면 상태만 바꾸고(고르기·⋯ 펼치기·찾기 입력), 넘기거나 닫으면 원래대로. 문서 내용은 안 바뀜
R("function guideRect(step){if(!step)return null;const els=[step.target,...(step.extra||[])].map(gq)",
  "function guideRect(step){if(!step)return null;const els=(PC_GD?.target&&step===GUIDE_STEPS[guideStep]?PC_GD.target:[step.target,...(step.extra||[])]).map(gq)")
R("guideMode='tour';guideStep=i;const s=GUIDE_STEPS[i],last=i===GUIDE_STEPS.length-1;",
  "guideMode='tour';guideStep=i;const s=GUIDE_STEPS[i],last=i===GUIDE_STEPS.length-1;pcGuideDemo(s);")
R("""<button type="button" class="rv-guide-next" data-guide="next">${last?'시작하기':'다음'}</button></div>`);}""",
  """${s.tryLabel?`<button type="button" class="pc-guide-try" data-guide="try">▶ ${s.tryLabel}</button>`:''}<button type="button" class="rv-guide-next" data-guide="next">${last?'시작하기':'다음'}</button></div>`);}""")
R("else if(a==='prev')guideGo(guideStep-1);else guideGo(guideStep+1);", "else if(a==='prev')guideGo(guideStep-1);else if(a==='try')pcGuideTry(b);else guideGo(guideStep+1);")
R("function closeGuide(done=true){document.querySelector('.rv-guide')?.remove();", "function closeGuide(done=true){pcGuideUndo();document.querySelector('.rv-guide')?.remove();")
R("function guideOpen(){", """let PC_GD=null; /*pc-v12560 사용법: 실제 동작으로 보여 주기*/
function pcGuideUndo(){const d=PC_GD;PC_GD=null;if(!d)return;try{
 if(d.pop)pcLockClose();
 if(d.find){const i=$('#pcFindInput'),l=$('#pcFindList');if(i)i.value='';if(l){l.hidden=true;l.innerHTML='';}}
 if(st.qbMore!==d.qb){st.qbMore=d.qb;pxStore.set('pc-qb-more',d.qb?'1':'0');}
 if(d.picked)setSelection(d.sel);else updateQuickBar();}catch(e){}}
function pcGuideDemo(s){pcGuideUndo();if(!s?.demo)return;const d=PC_GD={sel:[...st.selected],qb:st.qbMore};
 const txt=current().objects.filter(o=>o.kind==='text'&&!o.hidden&&!o.unplaced);
 const o=s.demo==='text'?(txt.find(o=>!o.locked)||txt[0]):s.demo==='lock'?(txt.find(o=>o.locked)||current().objects.find(o=>o.locked&&!o.hidden&&!o.unplaced)):null;
 if(o){if(st.qbMore){st.qbMore=false;}d.picked=1;setSelection([o.id]);}if(s.demo==='find')d.find=1;
 setTimeout(guidePlace,150);}
function pcGuideTry(btn){const s=GUIDE_STEPS[guideStep];if(!s?.demo)return;
 if(s.demo==='text'){const m=$('#quickBar [data-qb-more]');if(m)m.click();setTimeout(()=>{guidePlace();if(btn)btn.textContent=st.qbMore?'▶ 간단히 보기':'▶ ⋯ 더보기 눌러 보기';},280);}
 else if(s.demo==='lock'){const r=$('.ribbon [data-action=pageLockMenu]');if(!r)return;pcLockOpen(r);PC_GD.pop=1;PC_GD.target=['#pcLockPop .pc-lock-head','#pcLockPop .pc-lock-tip','.ribbon [data-action=pageLockMenu]'];setTimeout(guidePlace,60);if(btn)btn.disabled=true;}
 else if(s.demo==='find'){const i=$('#pcFindInput');if(!i)return;const w='투명';let k=0;const tick=()=>{if(!guideOpen())return;i.value=w.slice(0,++k);i.dispatchEvent(new Event('input',{bubbles:true}));if(k<w.length)setTimeout(tick,300);else setTimeout(guidePlace,120);};tick();}}
function guideOpen(){""")
R(""".rv-guide-actions .rv-guide-next{width:136px;flex:none;justify-content:center}""",
  """.rv-guide-actions .rv-guide-next{width:136px;flex:none;justify-content:center}
.rv-guide-actions button{white-space:nowrap}.rv-guide-actions .pc-guide-try{flex:none;margin:0 8px 0 auto;background:#EFF6FF;border-color:#93C5FD;color:#1D4ED8}/* v12.56 사용법 '▶ 해 보기' */""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.55.0 · 단추 겹침 정리';", "const BUILD_VERSION='PageCraft v12.56.0 · 한 기능 한 자리';")
R('Jungmin Jo · PageCraft v12.55.0</span>', 'Jungmin Jo · PageCraft v12.56.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
