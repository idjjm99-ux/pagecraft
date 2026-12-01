"""PageCraft v12.60.0 — 그라데이션 바로잡기
기준: v12.59.0 Lite.
 1) 고른 글자만 그라데이션: 글자 편집 중 일부를 고르고 '선택 글자'로 적용하면 그 글자만(감싼 span)
    전에는 고른 범위를 무시하고 글상자 글자 전체에 적용 + 편집이 풀림. 해제도 고른 글자만
    저장: 편집 끝날 때 textHtml로. 두 거르개(sanitizedRich·cleanRichHTML)가 그라데이션 span을 남김(정해진 모양만)
    편집 중 글자를 골라 둔 채 그라데이션을 열면 대상이 '선택 글자'로 바로 잡힘
 2) '페이지 배경과 같게' 단추: 개체·셀·표 대상일 때 페이지 배경 그라데이션(없으면 배경색)을 그대로 가져와 바로 적용
    → 따로 색을 바꾼 도형을 페이지 색에 다시 맞출 수 있음
 3) 각도 보존: 저장된 각도가 목록(0·45·90·135·180·270)에 없으면(예: 125°) 전엔 90°로 바뀌어 덮어씀 → '지금 각도'로 유지
 4) 페이지 목록 작은 그림: 큰 제목에 글자 그라데이션을 넣으면 테마 그라데이션이 비쳐 보이던 것 → 중간색 단색
Usage: python3 -I patch/patch_v12600.py <PageCraft_v12.59.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.59.0 · 사용법 그림 글자 박스 안'" in html, 'needs v12.59.0'
assert 'pc-v12600' not in html, 'already patched'

# ── 1-a) 거르개 두 곳: 그라데이션 span만 남김(각도 생략 = 180°, 색은 rgb/hex 2개) ──
GRAD_RE = r"/^linear-gradient\((?:(\d{1,3})deg, )?(rgb\(\d{1,3}, \d{1,3}, \d{1,3}\)|#[0-9a-f]{6}), (rgb\(\d{1,3}, \d{1,3}, \d{1,3}\)|#[0-9a-f]{6})\)$/i"
KEEP = ("{const gm=(SRC.backgroundImage||'').match(" + GRAD_RE + ");"
        "if(gm)styles.push('background-image:linear-gradient('+(gm[1]||180)+'deg,'+gm[2]+','+gm[3]+');-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent');}")
R("if(/^(underline|none)$/.test(td||''))styles.push('text-decoration:'+td)}const tag",
  "if(/^(underline|none)$/.test(td||''))styles.push('text-decoration:'+td);/*pc-v12600 고른 글자 그라데이션*/" + KEEP.replace('SRC', 'node.style') + "}const tag")
R("if(x.textDecoration&&/^(underline|none)$/.test(x.textDecoration))styles.push(`text-decoration:${x.textDecoration}`);}const tag",
  "if(x.textDecoration&&/^(underline|none)$/.test(x.textDecoration))styles.push(`text-decoration:${x.textDecoration}`);" + KEEP.replace('SRC', 'x') + "}const tag")

# ── 1-b) 적용: 편집 중 고른 글자가 있으면 그 글자만 ──
R("""function applyUnifiedGradient(clear){""",
"""function pcGradRange(o){ /*pc-v12600 편집 중 이 개체 글자 안에서 고른 범위(없으면 null)*/
 if(!o||st.editing?.id!==o.id)return null;const c=$(`#stageHost [data-object-id="${CSS.escape(o.id)}"] .rv-text-content`);if(!c)return null;
 const sel=getSelection(),r=sel?.rangeCount&&c.contains(sel.getRangeAt(0).commonAncestorContainer)?sel.getRangeAt(0).cloneRange():st.selectionRange?.cloneRange();
 return r&&!r.collapsed&&c.contains(r.commonAncestorContainer)?{c,r}:null;}
function pcGradSel(o,g,clear){ /*고른 글자만 감싸 그라데이션. 저장은 편집 끝날 때(textHtml). 실행 취소 단위도 서식(굵게·색)과 같음*/
 const x=pcGradRange(o);if(!x)return false;const {c,r}=x,sel=getSelection();
 const strip=e=>{for(const k of ['background-image','-webkit-background-clip','background-clip','-webkit-text-fill-color'])e.style.removeProperty(k);if(!e.getAttribute('style')){e.replaceWith(...e.childNodes);}};
 if(clear){const hit=[...c.querySelectorAll('span')].filter(e=>e.style.backgroundImage&&r.intersectsNode(e));hit.forEach(strip);c.focus({preventScroll:true});status(hit.length?'그라데이션 해제 · 고른 글자':'고른 글자에 그라데이션 없음');return true;}
 const s=document.createElement('span');s.style.backgroundImage=`linear-gradient(${g.angle}deg,${g.from},${g.to})`;s.style.setProperty('-webkit-background-clip','text');s.style.setProperty('background-clip','text');s.style.setProperty('-webkit-text-fill-color','transparent');
 try{r.surroundContents(s)}catch(e){s.append(r.extractContents());r.insertNode(s)}
 [...s.querySelectorAll('span')].filter(e=>e.style.backgroundImage).forEach(strip); // 안쪽 옛 그라데이션은 걷어냄(겹침 방지)
 const n=document.createRange();n.selectNodeContents(s);sel?.removeAllRanges();sel?.addRange(n);st.selectionRange=n.cloneRange();c.focus({preventScroll:true});
 status('그라데이션 적용 · 고른 글자');return true;}
function pcGradPage(){ /*페이지 배경과 같은 색: 배경 그라데이션 → 없으면 배경색 한 색*/
 const p=current(),g=p.gradient?.enabled?p.gradient:null;if(g)return {from:M.hex(g.from,'#FFFFFF'),to:M.hex(g.to,'#FFFFFF'),angle:Number.isFinite(Number(g.angle))?Number(g.angle):90};
 const c=M.hex(p.pageBgColor||PALETTES.find(t=>t.id===p.themeId)?.panel,'#FFFFFF');return {from:c,to:c,angle:90};}
function applyUnifiedGradient(clear){""")
R("""const o=obj();if(['object','text','table','cell'].includes(target)&&!o)return;
 if(target==='cell'""", """const o=obj();if(['object','text','table','cell'].includes(target)&&!o)return;
 if(target==='text'&&pcGradSel(o,gradient,clear)){renderUnifiedGradientPanel(true);return;}
 if(target==='cell'""")

# ── 1-c) 열 때 대상: 고른 글자가 있으면 '선택 글자' ──
R("const root=prepareGradientPanel();st.gradientTarget=gradientDefaultTarget();root.hidden=false;",
  "const root=prepareGradientPanel();st.gradientTarget=pcGradRange(obj())?'text':gradientDefaultTarget();root.hidden=false;")
R("text:'선택한 글상자 안의 글자 전체에 적용합니다.'",
  "text:pcGradRange(obj())?'편집 중 고른 글자에만 적용합니다.':'글상자 글자 전체에 적용합니다. 일부만: 글자를 두 번 눌러 고른 뒤 적용.'")

# ── 2) '페이지 배경과 같게' 단추(개체·셀·표 대상만 보임) ──
R('<div class="rv-gradient-hint" id="rvGradientHint"></div><div class="rv-gradient-actions">',
  '<div class="rv-gradient-hint" id="rvGradientHint"></div><button type="button" class="rv-gradient-page" data-gradient-page>페이지 배경과 같게</button><div class="rv-gradient-actions">')
R("if(e.target.closest('[data-gradient-clear]')){applyUnifiedGradient(true);return;}});",
  "if(e.target.closest('[data-gradient-clear]')){applyUnifiedGradient(true);return;}if(e.target.closest('[data-gradient-page]')){const g=pcGradPage();root.querySelector('#rvGradientFrom').value=g.from;root.querySelector('#rvGradientTo').value=g.to;pcGradAngle(root,g.angle);applyUnifiedGradient(false);return;}});")
R("root.querySelector('#rvGradientHint').textContent=notes[st.gradientTarget]||'';updateUnifiedGradientPreview();",
  "root.querySelector('#rvGradientHint').textContent=notes[st.gradientTarget]||'';root.querySelector('[data-gradient-page]').hidden=!['object','cell','table'].includes(st.gradientTarget);updateUnifiedGradientPreview();")

# ── 3) 각도 보존 ──
R("root.querySelector('#rvGradientAngle').value=String([0,45,90,135,180,270].includes(Number(g.angle))?g.angle:90);}",
  "pcGradAngle(root,g.angle);}")
R("function updateUnifiedGradientPreview(){",
  """function pcGradAngle(root,v){ /*pc-v12600 목록에 없는 각도(예: 125°)도 그대로 — 전엔 90°로 바뀌어 덮어씀*/
 const a=root.querySelector('#rvGradientAngle'),s=String(Math.round(Number.isFinite(Number(v))?Number(v):90));a.querySelector('[data-pc-ang]')?.remove();
 if(![...a.options].some(o=>o.value===s)){const op=new Option('지금 각도 '+s+'°',s);op.dataset.pcAng='1';a.add(op);}a.value=s;}
function updateUnifiedGradientPreview(){""")

# ── 4) 작은 그림: 글자 그라데이션이면 테마 큰 제목 그라데이션 끔 ──
R("}else if(s.textGradient){content.style.color=mixColors(s.textGradient.from,s.textGradient.to,.5);}",
  "}else if(s.textGradient){content.style.color=mixColors(s.textGradient.from,s.textGradient.to,.5);content.style.backgroundImage='none';content.style.webkitTextFillColor='currentColor';} /*pc-v12600 작은 그림: 테마 제목 그라데이션 비침 막음*/")

# ── CSS: 그라데이션 창 구역 ──
R("#rvGradientPanel .rv-gradient-actions{display:flex;gap:8px}",
  "#rvGradientPanel .rv-gradient-actions{display:flex;gap:8px}\n"
  "#rvGradientPanel .rv-gradient-page{width:100%;margin:0 0 8px;padding:7px 5px;border-radius:7px;font-weight:700;cursor:pointer;border:1px dashed #acc1d5;background:#fff;color:#1e4a6c}\n"
  "#rvGradientPanel .rv-gradient-page:hover{background:#f0f6fb}\n"
  "#rvGradientPanel .rv-gradient-page[hidden]{display:none}")

# ── 버전 문자열 ──
R("const BUILD_VERSION='PageCraft v12.59.0 · 사용법 그림 글자 박스 안';", "const BUILD_VERSION='PageCraft v12.60.0 · 그라데이션 바로잡기';")
R('Jungmin Jo · PageCraft v12.59.0</span>', 'Jungmin Jo · PageCraft v12.60.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
