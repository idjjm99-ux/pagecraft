"""PageCraft v12.52.0 — 장식선 색·빈 곳 붙여넣기·Esc 저장
기준: v12.51.0 Lite.
 1) (할 일 적기)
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

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.51.0 · UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤';", "const BUILD_VERSION='PageCraft v12.52.0 · 장식선 색·빈 곳 붙여넣기·Esc 저장';")
R('Jungmin Jo · PageCraft v12.51.0</span>', 'Jungmin Jo · PageCraft v12.52.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
