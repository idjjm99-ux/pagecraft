"""PageCraft v12.52.0 — 장식선 색·빈 곳 붙여넣기·Esc 저장
기준: v12.51.0 Lite.
 1) 장식선 색(구분선 색·강조 띠 색) 2) 빈 곳 붙여넣기(바깥 글자 → 새 글 상자, 엑셀 칸 → 새 표) 3) Esc = 저장하고 편집 끝
Usage: python3 -I patch/patch_v12520.py <PageCraft_v12.51.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.51.0 · UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤'" in html, 'needs v12.51.0'
assert 'pc-v12520' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12520*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# ── 1) 장식선 색: 구분선 색(var(--rule))·강조 띠 색(var(--accent) 계열), 페이지마다 · 기본값이면 저장 안 함 ──
# 그리기: 장식선(숨기기와 같은 대상: line·polyline·짧은 변 ≤10 rect)에 data-pc-decor=rule|accent 표시, 색이 있으면 칠함
R("""stage.dataset.decorHidden=String(n);}""",
  """stage.dataset.decorHidden=String(n);}
  else{/*pc-v12520 장식선 색*/const RC=page.decorRuleColor,AC=page.decorAccentColor,ACC=['var(--accent)','var(--accentband)','var(--accent2)'];
   svgDecor.querySelectorAll('line,polyline,rect').forEach(el=>{const isR=el.tagName==='rect';if(isR){const w=parseFloat(el.getAttribute('width')),hh=parseFloat(el.getAttribute('height'));if(!(Number.isFinite(w)&&Number.isFinite(hh)&&Math.min(w,hh)<=10))return;}
    const a=isR?'fill':'stroke',v=String(el.getAttribute(a)||'').replace(/\\s/g,'');if(v==='var(--rule)'){el.dataset.pcDecor='rule';if(RC)el.setAttribute(a,RC);}else if(ACC.includes(v)){el.dataset.pcDecor='accent';if(AC)el.setAttribute(a,AC);}});}""")
R("""if(page.hideDecor)stage.classList.add('pc-nodecor');""",
  """if(page.hideDecor)stage.classList.add('pc-nodecor');else if(page.decorAccentColor)stage.style.setProperty('--pc-decor-accent',page.decorAccentColor);""")
# 카드 윗줄 띠(양식 틀·강조 카드): 강조 띠 색을 따름
R("""paint.style.background=template?'var(--accent)':'var(--rv-fill-bg,transparent)';""",
  """paint.style.background=template?'var(--pc-decor-accent,var(--accent))':'var(--rv-fill-bg,transparent)';""")
R(""".rv-card-top-band{position:absolute;top:0;height:7px;z-index:3;pointer-events:none;background:var(--accent);""",
  """.rv-card-top-band{position:absolute;top:0;height:7px;z-index:3;pointer-events:none;background:var(--pc-decor-accent,var(--accent));""")
# 설정 칸: [장식선 숨기기] 아래 두 칸 + [자동] + 모든 페이지
R("""${p.hideDecor?'양식 장식선 다시 보이기':'양식 장식선 숨기기 (이 페이지)'}</button>`""",
  """${p.hideDecor?'양식 장식선 다시 보이기':'양식 장식선 숨기기 (이 페이지)'}</button>`+pcDecorRows(p)""")
R("""function setProperty(field,value){
 const o=obj(),p=current();""",
  """function pcDecorRows(p){/*pc-v12520*/const c=V.bgObj(p,PALETTES),hx=v=>M.isHex(v||'')?String(v).slice(0,7):'#888888',dis=p.hideDecor?' disabled':'';
 const one=(label,field,key,def)=>`<label class="prop-row pc-decor-row"><span>${label}</span><input data-prop="${field}" type="color" value="${hx(p[field]||def)}"${dis}><button type="button" class="inspect-button pc-decor-auto" data-action="pageDecorAuto" data-decor="${key}"${dis}${p[field]?'':' aria-pressed="true"'}>자동</button></label>`;
 return one('구분선 색','decorRuleColor','rule',c.rule)+one('강조 띠 색','decorAccentColor','accent',c.accent)+`<button type="button" class="inspect-button" data-action="pageDecorAll"${dis}>장식선 색 모든 페이지에 적용</button>`;}
function setProperty(field,value){
 const o=obj(),p=current();
 if(field==='decorRuleColor'||field==='decorAccentColor'){if(!M.isHex(value||''))return false;return mutate(()=>{p[field]=String(value).toLowerCase();});}""")
R("""case 'pageResetBackground':""",
  """case 'pageDecorAuto':{const f=event?.target?.closest?.('[data-decor]')?.dataset.decor==='rule'?'decorRuleColor':'decorAccentColor';if(f in current())mutate(()=>{delete current()[f];});break;}
  case 'pageDecorAll':{const src=current(),ks=['decorRuleColor','decorAccentColor'];mutate(()=>{for(const q of st.project.pages)if(q!==src)for(const k of ks){if(src[k])q[k]=src[k];else delete q[k];}});status('장식선 색을 모든 페이지에 적용했습니다 · Ctrl+Z로 되돌리기');break;}
  case 'pageResetBackground':""")
# 설정 찾기
R("""['양식 장식선 숨기기','페이지 설정 › 페이지 배경',""",
  """['양식 장식선 색 (구분선 색·강조 띠 색)','페이지 설정 › 페이지 배경','장식선 색 구분선 색 띠 색 선 색 강조 띠 장식 색','page','page','구분선 색'],
 ['양식 장식선 숨기기','페이지 설정 › 페이지 배경',""")
# 설정 칸 줄: 색 칸 + [자동] 한 줄
R(""".inspect-button[data-action=pageToggleDecor][aria-pressed=true]{background:#EEF4FC;border-color:#1D4ED8;color:#1D4ED8}""",
  """.inspect-button[data-action=pageToggleDecor][aria-pressed=true]{background:#EEF4FC;border-color:#1D4ED8;color:#1D4ED8}
.pc-decor-row{grid-template-columns:78px minmax(0,1fr) auto}.pc-decor-row .pc-decor-auto{width:auto;margin:0;padding:4px 10px}.pc-decor-auto[aria-pressed=true]{background:#EEF4FC;border-color:#1D4ED8;color:#1D4ED8}.pc-decor-row :disabled{opacity:.45;cursor:not-allowed}""")

# ── 2) 빈 곳 붙여넣기: 바깥에서 복사한 글자 → 새 글 상자, 탭으로 나뉜 칸(엑셀·시트) → 새 표 ──
R("""const PC_MARK_RE=/^\\[페이지공방 개체 \\d+개 복사 [0-9a-z]+\\]$/;""",
  """const PC_MARK_RE=/^\\[페이지공방 개체 \\d+개 복사 [0-9a-z]+\\]$/;
/*pc-v12520 빈 곳 붙여넣기*/
function pcPastePlace(w,h){const mp=st.pcMouse&&st.pcMouse.page===current().id?st.pcMouse:null,cx=mp?mp.x:M.W/2,cy=mp?mp.y:M.H/2;return {x:Math.round(M.clamp(cx-w/2,0,M.W-w)),y:Math.round(M.clamp(cy-h/2,0,M.H-h)),mp:!!mp};}
function pcPasteAdd(o,msg,mp){const p=current();o.z=Math.max(90,...p.objects.map(x=>x.z))+1;const ok=mutate(()=>{p.objects.push(o);st.selected=new Set([o.id]);});if(ok!==false)status(msg+' · '+(mp?'마우스 위치':'페이지 가운데')+' · Ctrl+Z로 되돌리기');return ok!==false;}
function pcPasteNewText(raw){const txt=String(raw||'').replace(/\\r\\n?/g,'\\n').replace(/^\\n+|\\s+$/g,'').slice(0,20000);if(!txt)return false;
 const fs=28,em=l=>[...l].reduce((a,ch)=>a+(ch.charCodeAt(0)>255?1:.56),0),lines=txt.split('\\n'),w=Math.round(M.clamp(Math.max(...lines.map(em))*fs+36,220,900));
 const rows=lines.reduce((a,l)=>a+Math.max(1,Math.ceil(em(l)*fs/(w-36))),0),h=Math.round(M.clamp(rows*fs*1.45+24,60,700)),pl=pcPastePlace(w,h);
 const o=M.blankObject('text',pl.x,pl.y,w,h);o.text=txt;return pcPasteAdd(o,'붙여넣은 글자로 새 글 상자를 만들었습니다',pl.mp);}
function pcPasteGrid(raw){if(!/\\t/.test(raw))return null;const rows=pcTSV(raw).filter((r,i,a)=>i<a.length-1||r.some(c=>String(c).trim()));if(!rows.length)return null;
 const lines=String(raw).replace(/\\r\\n?/g,'\\n').replace(/\\n+$/,'').split('\\n'),cnt=new Set(lines.map(l=>l.split('\\t').length)),C=rows[0].length;
 return C>=2&&(cnt.size===1||/"/.test(raw))&&rows.some(r=>String(r[0]).trim())?rows:null;}
function pcPasteNewTable(raw,rows=pcPasteGrid(raw)){if(!rows)return false;
 const C=rows[0].length,R=rows.length;if(R>15||C>10){status(`표는 최대 15행 × 10열입니다. 붙여넣을 데이터: ${R}행 × ${C}열`);return false;}
 const even=n=>{const a=Array.from({length:n},()=>Math.round(10000/n)/100);a[n-1]=Math.round((100-a.slice(0,-1).reduce((x,y)=>x+y,0))*100)/100;return a;};
 const w=Math.min(900,C*150),h=Math.min(700,R*44),pl=pcPastePlace(w,h),o=M.blankObject('table',pl.x,pl.y,w,h);
 o.table.cells=rows.map(r=>r.map(c=>String(c??'').slice(0,1000)));o.table.colWidths=even(C);o.table.rowHeights=even(R);
 const fmt=typeof pcClipFormats==='function'?pcClipFormats(PC_CLIP_HTML,R,C):null;PC_CLIP_HTML='';let nf=0;
 if(fmt)for(let i=0;i<R;i++)for(let j=0;j<C;j++){const f=fmt[i]?.[j];if(!f||!(f.bold||f.textColor||f.fill))continue;const cs={};if(f.bold)cs.bold=true;if(f.textColor)cs.textColor=f.textColor;if(f.fill){cs.fill=f.fill;cs.gradient=null;}(o.table.cellStyles||={})[i+':'+j]=cs;nf++;}
 return pcPasteAdd(o,`붙여넣은 칸으로 새 표(${R}행 × ${C}열)를 만들었습니다`+(nf?` · 서식 ${nf}칸 함께`:''),pl.mp);}
const PC_PASTE_POPS='#symbolPicker:not([hidden]),#placementPicker:not([hidden]),#insertPicker:not([hidden]),#rightMenu:not([hidden]),#pcSavePanel:not([hidden]),#pcLockPop,#pcTcPanel,#pcCcPanel,.rv-guide';""")
R(""" if(waited){e.preventDefault();pasteSelectedObjects();}}
window.addEventListener('paste',pcPasteRoute,true);""",
  """ const raw=dt?.getData('text/plain')||'';
 if(text&&!window.pcGridPasteTarget?.()&&!document.querySelector('dialog[open]')&&!(PC_PASTE.unsynced&&st.objectClipboard?.length)){e.preventDefault();e.stopImmediatePropagation();
  if([...document.querySelectorAll(PC_PASTE_POPS)].some(x=>x.getClientRects().length)){status('열린 창을 닫은 뒤(Esc) 붙여넣으세요.');return;}const grid=pcPasteGrid(raw);if(grid)pcPasteNewTable(raw,grid);else pcPasteNewText(raw);return;}
 if(waited){e.preventDefault();pasteSelectedObjects();}}
window.addEventListener('paste',pcPasteRoute,true);""")
R("""does:'복사 / 마우스 위치에 붙여넣기 (표·그래프 선택 중이면 엑셀·시트 칸 붙여넣기, 클립보드에 캡처 그림만 있으면 그림으로)'""",
  """does:'복사 / 마우스 위치에 붙여넣기 (표·그래프 선택 중이면 엑셀·시트 칸 붙여넣기, 클립보드에 캡처 그림만 있으면 그림으로, 빈 곳: 바깥 글자 → 새 글 상자 · 엑셀 칸 → 새 표)'""")

# 2-1) 앱 복사 표시 글자가 클립보드에 들어갔는지 기억: 못 들어갔으면(권한 없음 등) 붙여넣기는 복사한 개체로(예전 동작)
R("""try{navigator.clipboard?.writeText?.(PC_PASTE.marker)?.catch?.(()=>{});}catch(err){}status(items.length+'개 개체 복사됨""",
  """PC_PASTE.unsynced=true;try{const w=navigator.clipboard?.writeText?.(PC_PASTE.marker);if(w?.then)w.then(()=>{PC_PASTE.unsynced=false;},()=>{});}catch(err){}status(items.length+'개 개체 복사됨""")
R("""e.clipboardData.setData('text/plain',PC_PASTE.marker);e.preventDefault();},true);""",
  """e.clipboardData.setData('text/plain',PC_PASTE.marker);PC_PASTE.unsynced=false;e.preventDefault();},true);""")
R("""case 'copySelection':copySelectedObjects();break;""",
  """case 'copySelection':if(copySelectedObjects()){PC_PASTE.copyAt=performance.now();try{document.execCommand('copy');}catch(err){}}break;""")

# ── 3) Esc = 저장하고 편집 끝(파워포인트와 같음). 버리려면 Ctrl+Z. 한글 조합 중 Esc는 무시 ──
R("""if(st.editing){finishEditing(false);e.preventDefault();return}hideMenus();return}""",
  """if(st.editing){if(e.isComposing||e.keyCode===229)return;finishEditing(true);e.preventDefault();return}/*pc-v12520 Esc 저장*/hideMenus();return}""")
R("""e.preventDefault();e.stopPropagation();cell.innerText=cell.dataset.editStart??cell.innerText;cell.blur();findCell(id,row,col)?.focus({preventScroll:true});return;""",
  """if(e.isComposing||e.keyCode===229)return;e.preventDefault();e.stopPropagation();cell.blur();findCell(id,row,col)?.focus({preventScroll:true});return;""")
R("""else if(e.key==='Escape'){e.preventDefault();span.textContent=original;finish(false);}""",
  """else if(e.key==='Escape'){e.preventDefault();span.blur();}""")
R("""does:'셀 편집 / 취소 / 다음·이전 셀'""", """does:'셀 편집 / 편집 끝(저장) / 다음·이전 셀'""")
R("""배치 취소 → 글 편집 끝 → 메뉴 닫기""", """배치 취소 → 글 편집 끝(저장) → 메뉴 닫기""")
R("""does:'칸 삭제 / 칸 선택 해제 / 칸 글 편집'""", """does:'칸 삭제 / 칸 선택 해제(글 편집 중이면 저장하고 끝) / 칸 글 편집'""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.51.0 · UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤';", "const BUILD_VERSION='PageCraft v12.52.0 · 장식선 색·빈 곳 붙여넣기·Esc 저장';")
R('Jungmin Jo · PageCraft v12.51.0</span>', 'Jungmin Jo · PageCraft v12.52.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
